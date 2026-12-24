
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
import random

from django.contrib.auth.hashers import make_password, check_password

from .models import EmailOTP
import requests
import os
import os
import requests
import secrets

from django.shortcuts import render, redirect
from django.utils import timezone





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

        # Send OTP through Brevo API
        try:
            response = requests.post(
                "https://api.brevo.com/v3/smtp/email",
                headers={
                    "accept": "application/json",
                    "api-key": os.getenv("BREVO_API_KEY"),
                    "content-type": "application/json"
                },
                json={
                    "sender": {
                        "name": "Talkzy",
                        "email": os.getenv("BREVO_SENDER_EMAIL")
                    },
                    "to": [
                        {
                            "email": email,
                            "name": full_name
                        }
                    ],
                    "subject": "Your Talkzy Verification Code",
                    "textContent": f"""
Hello {full_name},

Welcome to Talkzy!

Your email verification code is: {otp}

This OTP is valid for 5 minutes.

If you did not request this verification,
please ignore this email.

Regards,
Team Talkzy
"""
                },
                timeout=20
            )

            print("BREVO RESPONSE:", response.status_code)
            response.raise_for_status()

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
               return render(request, 'accounts/verify_otp.html', {
               'error': 'OTP expired. Please request a new OTP.'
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



def resend_otp_view(request):

    if request.method != 'POST':
        return redirect('verify_otp')

    email = request.session.get('pending_email')

    if not email:
        return redirect('register')

    otp_record = EmailOTP.objects.filter(email=email).first()

    if not otp_record:
        request.session.pop('pending_email', None)
        return redirect('register')

    # Check 60-second resend cooldown
    last_sent = request.session.get('otp_last_sent_at')

    if last_sent:
        elapsed = timezone.now().timestamp() - last_sent

        if elapsed < 60:
            remaining = int(60 - elapsed)

            return render(request, 'accounts/verify_otp.html', {
                'error': f'Please wait {remaining} seconds before requesting another OTP.'
            })

    # Generate a new six-digit OTP
    new_otp = str(secrets.randbelow(900000) + 100000)

    # Send the new OTP through Brevo
    url = "https://api.brevo.com/v3/smtp/email"

    headers = {
        "accept": "application/json",
        "api-key": os.getenv("BREVO_API_KEY"),
        "content-type": "application/json"
    }

    payload = {
        "sender": {
            "name": "Talkzy",
            "email": os.getenv("BREVO_SENDER_EMAIL")
        },
        "to": [
            {
                "email": email
            }
        ],
        "subject": "Your New Talkzy OTP",
        "textContent": f"Your new Talkzy verification OTP is {new_otp}. It is valid for 5 minutes."
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=20
        )

        response.raise_for_status()

        # Update the OTP in the database
        otp_record.otp = make_password(new_otp)
        otp_record.created_at = timezone.now()
        otp_record.save(update_fields=['otp', 'created_at'])

        # Start the 60-second cooldown
        request.session['otp_last_sent_at'] = timezone.now().timestamp()

        return render(request, 'accounts/verify_otp.html', {
            'success': 'A new OTP has been sent to your email.'
        })

    except Exception as e:
        print("Brevo resend OTP error:", str(e))

        return render(request, 'accounts/verify_otp.html', {
            'error': 'Unable to resend OTP. Please try again later.'
        })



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