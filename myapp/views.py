import json
import os
import io
import threading
from django.core.cache import cache
from rest_framework.views import APIView
import hashlib
import secrets
from django.shortcuts import render
from django.conf import settings
from django.contrib.auth.models import User
from django.core.mail import EmailMultiAlternatives
from django.contrib.auth import get_user_model
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor

from .models import Question, Option, UserResult, CareerRoadmap
from django.core.mail import send_mail


# --- 1. Page Views ---
def login_page(request):
    return render(request, 'login.html')

def register_page(request):
    return render(request, 'register.html')

def quiz_view(request):
    return render(request, 'quiz.html')

def dashboard_view(request):
    return render(request, 'dashboard.html')





# ----------------------

@api_view(['POST'])
def register_user(request):
    data = request.data
    try:
        if User.objects.filter(username=data['email']).exists():
            return Response({'error': 'Email already exists'}, status=status.HTTP_400_BAD_REQUEST)

        # 1. Create the user
        user = User.objects.create_user(
            username=data['email'],
            email=data['email'],
            password=data['password'],
            first_name=data.get('name', ''),
        )

        # 2. Setup the email content
        subject = 'Welcome to FindMyCareer - Registration Successful'
        message = f"""
        Hi {user.first_name},
        
        Your account has been created successfully at FindMyCareer!
        
        Here are your login details:
        Email/Username: {user.email}
        Password: {data['password']}
        
        Please keep this information secure.
        
        Best regards,
        The FindMyCareer Team
        """
        
        # 3. Send email in the BACKGROUND so the frontend doesn't have to wait
        def send_email_async():
            send_mail(
                subject, 
                message, 
                settings.DEFAULT_FROM_EMAIL, 
                [user.email], 
                fail_silently=True
            )
            
        threading.Thread(target=send_email_async).start()

        # This response is returned instantly while the email sends in the background
        return Response({'message': 'User created successfully'}, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_questions(request):
    questions = Question.objects.prefetch_related('options').all().order_by('order')
    data = []
    for q in questions:
        options = [
            {'id': opt.id, 'text_en': opt.text_en}
            for opt in q.options.all()
        ]
        data.append({
            'id': q.id,
            'text_en': q.text_en,
            'options': options,
        })
    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_quiz(request):
    data = request.data
    answers = data.get('answers', {})
    user = request.user

    # Extract current_status safely
    current_status = answers.pop('current_status', 'Not Specified')

    # 1. Calculate category scores
    category_scores = {}
    for q_id, opt_id in answers.items():
        try:
            option = Option.objects.get(id=opt_id)
            category_scores[option.category] = category_scores.get(option.category, 0) + 1
        except Option.DoesNotExist:
            continue

    # 2. Top category
    top_category = (
        max(category_scores, key=category_scores.get) if category_scores else 'web_dev'
    )
    top_category = top_category.strip().lower()
    matching_answers_count = category_scores.get(top_category, 0)

    # 3. Fetch roadmap data
    image_url = None
    try:
        roadmap = CareerRoadmap.objects.get(category_code=top_category)
        career_title = roadmap.title
        description  = roadmap.description
        tags   = [t for t in [roadmap.tag1, roadmap.tag2, roadmap.tag3] if t]
        skills = [roadmap.skill1, roadmap.skill2, roadmap.skill3]

        if roadmap.image:
            image_url = roadmap.image.url
    except CareerRoadmap.DoesNotExist:
        career_names = {
            'game_dev': 'Game Developer', 'data_science': 'Data Scientist',
            'web_dev': 'Web Developer', 'cyber_security': 'Cybersecurity Analyst',
            'ui_ux': 'UI/UX Designer', 'devops': 'DevOps Engineer',
            'mobile_dev': 'Mobile App Developer', 'ai_ml': 'AI/Machine Learning Engineer',
        }
        career_title = career_names.get(top_category, 'Software Engineer')
        description  = f"You are a strong fit for {career_title}."
        tags   = ["Problem Solving", "Tech Skills"]
        skills = ["Learn Basics", "Build Projects", "Create Portfolio"]

    # 4. Save result (Keep this, or remove if you don't need it anymore)
    UserResult.objects.create(
        name=user.first_name,
        phone=data.get('phone', ''),
        current_status=current_status,
        recommended_career=career_title,
    )

    # 5. Return response (No PDF generated here anymore, we generate it during Email)
    return Response({
        'success':          True,
        'career':           career_title,
        'description':      description,
        'matching_answers': matching_answers_count,
        'tags':             tags,
        'skills':           skills,
        'image_url':        image_url,
    })


# --- 3. NEW: Send Roadmap via Email API ---
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_roadmap_email(request):
    data = request.data
    name = data.get('name')
    email = data.get('email')
    career = data.get('career')

    if not name or not email or not career:
        return Response({'error': 'Missing required fields'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # 1. DYNAMICALLY GENERATE PDF in Memory
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        
        # --- PDF Design ---
        p.setFillColor(HexColor('#0d6efd'))
        p.rect(0, 750, 612, 42, fill=True, stroke=False)
        p.setFillColor(HexColor('#ffffff'))
        p.setFont("Helvetica-Bold", 18)
        p.drawString(50, 762, f"FindMyCareer: {career} Roadmap")
        
        p.setFillColor(HexColor('#333333'))
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, 700, f"Hello {name},")
        
        p.setFont("Helvetica", 12)
        p.drawString(50, 680, f"Based on your quiz results, you are a great fit for a career as a {career}!")
        
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, 640, "Your Step-by-Step Roadmap:")
        
        p.setFont("Helvetica", 11)
        y_position = 610
        
        # Custom roadmaps depending on the career
        roadmaps = {
            'Full Stack Developer': [
                "1. Learn HTML, CSS, and JavaScript fundamentals.",
                "2. Master a frontend framework (React, Vue, or Angular).",
                "3. Learn backend development (Node.js, Python/Django, or PHP).",
                "4. Understand databases (SQL and NoSQL).",
                "5. Build 3-5 full stack projects and host them on GitHub."
            ],
            'UI/UX Designer': [
                "1. Learn design principles (color, typography, layout).",
                "2. Master a design tool like Figma or Adobe XD.",
                "3. Understand User Research and Wireframing.",
                "4. Learn Prototyping and interactive design.",
                "5. Create a strong portfolio showcasing 3-5 case studies."
            ],
            'Cybersecurity Analyst': [
                "1. Learn Networking basics (TCP/IP, DNS, OSI Model).",
                "2. Master an OS (Linux/Windows Server).",
                "3. Understand security concepts (Firewalls, Encryption).",
                "4. Get certified (CompTIA Security+, CEH).",
                "5. Practice on platforms like TryHackMe or HackTheBox."
            ],
            'Data Scientist': [
                "1. Learn Python and SQL.",
                "2. Understand Statistics and Probability.",
                "3. Master Data Manipulation (Pandas, NumPy).",
                "4. Learn Machine Learning (Scikit-Learn).",
                "5. Build a portfolio of data projects on Kaggle."
            ]
        }
        
        # Fallback if career is not in the predefined list
        steps = roadmaps.get(career, [
            f"1. Research the core skills required for {career}.",
            "2. Learn a foundational programming language (Python, Java).",
            "3. Build practical projects to apply your knowledge.",
            "4. Create a portfolio and update your resume.",
            "5. Network with professionals on LinkedIn."
        ])

        for step in steps:
            p.drawString(60, y_position, step)
            y_position -= 25

        p.setFont("Helvetica-Oblique", 10)
        p.drawString(50, 100, "This roadmap was generated dynamically by FindMyCareer AI.")

        p.showPage()
        p.save()
        
        pdf_bytes = buffer.getvalue()
        buffer.close()

        # 2. SEND EMAIL
        subject = f"Your {career} Roadmap from FindMyCareer 🚀"
        text_content = f"Hi {name},\n\nAttached is your personalized roadmap to become a {career}.\n\nBest,\nFindMyCareer Team"
        
        email_msg = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=None, # Uses DEFAULT_FROM_EMAIL from settings
            to=[email]
        )
        
        # Attach the generated PDF
        email_msg.attach(f"{career.replace(' ', '_')}_Roadmap.pdf", pdf_bytes, 'application/pdf')
        email_msg.send()

        return Response({'success': True, 'message': 'Email sent successfully'})

    except Exception as e:
        print(f"Email Error: {e}")
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    



# ======================== forgot password ========================

User = get_user_model()

# ---------------- Config ----------------
OTP_TTL      = 300   # 5 min
TOKEN_TTL    = 600   # 10 min
RESEND_GAP   = 60    # seconds between OTP requests
MAX_ATTEMPTS = 5


def _hash(v: str) -> str:
    return hashlib.sha256(v.encode()).hexdigest()


# ------------------------------------------------------------
# 1) SEND OTP  →  POST /api/forgot-password/
# ------------------------------------------------------------
@api_view(['POST'])
def forgot_password(request):
    email = (request.data.get('email') or '').strip().lower()
    if not email:
        return Response({"detail": "Email required."},
                        status=status.HTTP_400_BAD_REQUEST)

    # rate-limit resends
    if cache.get(f"otp_gap:{email}"):
        return Response({"detail": f"Wait {RESEND_GAP}s before retrying."},
                        status=status.HTTP_429_TOO_MANY_REQUESTS)

    user = User.objects.filter(email__iexact=email).first()
    generic = {"detail": "If this email is registered, an OTP has been sent."}
    if not user:
        return Response(generic, status=status.HTTP_200_OK)

    # secure 6-digit OTP
    raw_otp = f"{secrets.randbelow(1_000_000):06d}"

    # store hash in cache (in-memory only, never DB)
    cache.set(f"otp:{email}",       _hash(raw_otp), timeout=OTP_TTL)
    cache.set(f"otp_tries:{email}", 0,              timeout=OTP_TTL)
    cache.set(f"otp_gap:{email}",   1,              timeout=RESEND_GAP)

    # ---- ALWAYS send OTP via email (never show in UI) ----
    try:
        send_mail(
            subject="Your Password Reset OTP - FindMyCareer",
            message=(
                f"Hi {user.first_name or 'there'},\n\n"
                f"Your OTP for password reset is:\n\n"
                f"    {raw_otp}\n\n"
                f"This code is valid for {OTP_TTL // 60} minutes.\n"
                f"If you did not request this, please ignore this email.\n\n"
                f"Best regards,\nFindMyCareer Team"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,   # <-- surface SMTP errors
        )
    except Exception as e:
        import logging
        logging.getLogger(__name__).exception("OTP email failed: %s", e)
        return Response(
            {"detail": f"Could not send OTP email: {e}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response(generic, status=status.HTTP_200_OK)


# ------------------------------------------------------------
# 2) VERIFY OTP  →  POST /api/verify-otp/
# ------------------------------------------------------------
@api_view(['POST'])
def verify_otp(request):
    email = (request.data.get('email') or '').strip().lower()
    otp   = (request.data.get('otp')   or '').strip()

    if not email or not otp:
        return Response({"detail": "Email and OTP required."},
                        status=status.HTTP_400_BAD_REQUEST)

    stored = cache.get(f"otp:{email}")
    tries  = cache.get(f"otp_tries:{email}", 0)

    if not stored:
        return Response({"detail": "OTP expired or not requested."},
                        status=status.HTTP_400_BAD_REQUEST)
    if tries >= MAX_ATTEMPTS:
        cache.delete(f"otp:{email}")
        return Response({"detail": "Too many attempts. Request a new OTP."},
                        status=status.HTTP_400_BAD_REQUEST)

    cache.set(f"otp_tries:{email}", tries + 1, timeout=OTP_TTL)

    if _hash(otp) != stored:
        return Response({"detail": "Invalid OTP."},
                        status=status.HTTP_400_BAD_REQUEST)

    # success → burn OTP, issue short-lived token
    cache.delete(f"otp:{email}")
    cache.delete(f"otp_tries:{email}")

    token = secrets.token_urlsafe(24)
    cache.set(f"rst:{token}", email, timeout=TOKEN_TTL)

    return Response({"reset_token": token}, status=status.HTTP_200_OK)


# ------------------------------------------------------------
# 3) RESET PASSWORD  →  POST /api/reset-password/
#    (this is the ONLY place the password changes)
#    ✅ New password is also sent to the user's email
# ------------------------------------------------------------
@api_view(['POST'])
def reset_password(request):
    email        = (request.data.get('email')        or '').strip().lower()
    reset_token  = (request.data.get('reset_token')  or '').strip()
    new_password = (request.data.get('new_password') or '').strip()

    if not (email and reset_token and new_password):
        return Response({"detail": "Missing fields."},
                        status=status.HTTP_400_BAD_REQUEST)
    if len(new_password) < 8:
        return Response({"detail": "Password must be ≥ 8 characters."},
                        status=status.HTTP_400_BAD_REQUEST)

    token_email = cache.get(f"rst:{reset_token}")
    if not token_email or token_email != email:
        return Response({"detail": "Invalid or expired reset token."},
                        status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.filter(email__iexact=email).first()
    if not user:
        return Response({"detail": "User not found."},
                        status=status.HTTP_404_NOT_FOUND)

    user.set_password(new_password)          # hashed by Django
    user.save(update_fields=['password'])

    cache.delete(f"rst:{reset_token}")

    # ---- ✅ Send the new password to the user's email ----
    try:
        send_mail(
            subject="Password Reset Successful - FindMyCareer",
            message=(
                f"Hi {user.first_name or 'there'},\n\n"
                f"Your password has been reset successfully.\n\n"
                f"Your new password is:\n\n"
                f"    {new_password}\n\n"
                f"Please log in and change it if needed.\n"
                f"If you did not request this change, contact support immediately.\n\n"
                f"Best regards,\nFindMyCareer Team"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
    except Exception as e:
        import logging
        logging.getLogger(__name__).exception("New password email failed: %s", e)
        # Password IS already changed — just warn the user
        return Response(
            {"detail": "Password reset successful, but confirmation email could not be sent."},
            status=status.HTTP_200_OK,
        )

    return Response({"detail": "Password reset successful. Check your email."},
                    status=status.HTTP_200_OK)