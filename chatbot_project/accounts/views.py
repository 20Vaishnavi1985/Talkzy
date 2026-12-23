
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
import random

from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from .models import EmailOTP


def register_view(request):
    if request.method == 'POST':

        full_name = request.POST.get('full_name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        # Check required fields
        if not all([full_name, username, email, password, confirm_password]):
            return render(request, 'accounts/registration.html', {
                'error': 'All fields are required!'
            })

        # Check whether passwords match
        if password != confirm_password:
            return render(request, 'accounts/registration.html', {
                'error': 'Passwords do not match!'
            })

        # Validate password strength
        try:
            validate_password(password)
        except ValidationError as e:
            return render(request, 'accounts/registration.html', {
                'error': e.messages[0]
            })

        # Check username
        if User.objects.filter(username=username).exists():
            return render(request, 'accounts/registration.html', {
                'error': 'Username already exists!'
            })

        # Check email
        if User.objects.filter(email=email).exists():
            return render(request, 'accounts/registration.html', {
                'error': 'Email is already registered!'
            })

        # Generate a secure 6-digit OTP
        import secrets
        otp = f"{secrets.randbelow(900000) + 100000}"

        # Remove previous pending registration for this email
        EmailOTP.objects.filter(email=email).delete()

        # Store registration details temporarily
        EmailOTP.objects.create(
            full_name=full_name,
            username=username,
            email=email,
            password_hash=make_password(password),
            otp=make_password(otp)
        )

        # Send OTP through email
        try:
            result=send_mail(
                  subject='Your Talkzy Verification Code',
                  message=f"""
                Hello {full_name},
                Welcome to Talkzy!
                Your email verification code is:{otp}
                This OTP is valid for 5 minutes.
                If you did not request this verification,
                please ignore this email.

                Regards,
                Team Talkzy
                """,
                from_email=None,
                recipient_list=[email],
                fail_silently=False
              )
            print("EMAIL SEND RESULT:", result)
            print("OTP SENT TO:", email)
        except Exception as e:
                print("EMAIL ERROR:", e)

                EmailOTP.objects.filter(email=email).delete()

                return render(request, 'accounts/registration.html', {
                    'error': 'Unable to send OTP. Please try again.'
        })
        request.session['pending_email'] = email

        return redirect('verify_otp')

    return render(request, 'accounts/registration.html')


def verify_otp_view(request):

    email = request.session.get('pending_email')

    if not email:
        return redirect('register')

    if request.method == 'POST':

        entered_otp = request.POST.get('otp', '').strip()

        otp_record = EmailOTP.objects.filter(email=email).first()

        if not otp_record:
            return render(request, 'accounts/verify_otp.html', {
                'error': 'OTP not found. Please register again.'
            })

        if otp_record.is_expired():
            otp_record.delete()
            request.session.pop('pending_email', None)

            return render(request, 'accounts/verify_otp.html', {
                'error': 'OTP expired. Please register again.'
            })

        if not check_password(entered_otp, otp_record.otp):
            return render(request, 'accounts/verify_otp.html', {
                'error': 'Invalid OTP. Please try again.'
            })

        # Create the user after successful verification
        user = User(
            username=otp_record.username,
            email=otp_record.email,
            first_name=otp_record.full_name,
            password=otp_record.password_hash
        )
        user.save()

        otp_record.delete()
        request.session.pop('pending_email', None)

        return redirect('login')

    return render(request, 'accounts/verify_otp.html')


def login_view(request):
    if request.method == 'POST':

        # Get username or email entered by the user
        username_or_email = request.POST.get('username')
        password = request.POST.get('password')

        # Check whether the input is an email address
        if '@' in username_or_email:

            user_obj = User.objects.filter(email=username_or_email).first()

            if user_obj:
                username = user_obj.username
            else:
                username = None

        else:
            username = username_or_email

        # Authenticate the user
        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('chat_api')

        else:
            return render(request, 'accounts/login.html', {
                'error': 'Invalid username/email or password!'
            })

    return render(request, 'accounts/login.html')
def logout_view(request):
       logout(request)
       return redirect('Home')