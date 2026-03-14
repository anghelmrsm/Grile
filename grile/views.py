import random
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.db.models import Q

from .models import (
    CustomUser, Subject, Topic, Question,
    Test, TestAttempt, ArchiveExam, Resource
)
from .forms import RegisterForm, LoginForm


# ════════════════════════════════════════════
#  AUTH
# ════════════════════════════════════════════
def home(request):
    """Landing page."""
    subjects = Subject.objects.all()
    return render(request, 'grile/home.html', {'subjects': subjects})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bun venit, {user.first_name}! Contul a fost creat cu succes.')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'grile/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Utilizator sau parolă incorecte.')
    else:
        form = LoginForm()
    return render(request, 'grile/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


# ════════════════════════════════════════════
#  DASHBOARD
# ════════════════════════════════════════════
@login_required
def dashboard(request):
    user = request.user
    recent_attempts = TestAttempt.objects.filter(user=user, is_completed=True).order_by('-finished_at')[:5]
    radar_data = {
        'labels': ['Matematică', 'Informatică', 'Fizică'],
        'scores': [
            round(user.score_math, 1),
            round(user.score_info, 1),
            round(user.score_physics, 1),
        ]
    }
    subjects = Subject.objects.all()
    context = {
        'user': user,
        'recent_attempts': recent_attempts,
        'radar_data': radar_data,
        'subjects': subjects,
    }
    return render(request, 'grile/dashboard.html', context)


# ════════════════════════════════════════════
#  LEARNING MODULES
# ════════════════════════════════════════════
@login_required
def subject_list(request):
    subjects = Subject.objects.prefetch_related('topics').all()
    return render(request, 'grile/subject_list.html', {'subjects': subjects})


@login_required
def topic_questions(request, subject_slug, topic_id):
    """List questions for a specific topic with filters."""
    subject = get_object_or_404(Subject, name=subject_slug)
    topic = get_object_or_404(Topic, id=topic_id, subject=subject)

    difficulty = request.GET.get('difficulty', '')
    questions = Question.objects.filter(subject=subject, topic=topic)
    if difficulty:
        questions = questions.filter(difficulty=difficulty)

    context = {
        'subject': subject,
        'topic': topic,
        'questions': questions,
        'difficulty': difficulty,
    }
    return render(request, 'grile/topic_questions.html', context)


# ════════════════════════════════════════════
#  ARCHIVE
# ════════════════════════════════════════════
@login_required
def archive_list(request):
    exams = ArchiveExam.objects.all()
    return render(request, 'grile/archive_list.html', {'exams': exams})


@login_required
def archive_exam_start(request, exam_id):
    exam = get_object_or_404(ArchiveExam, id=exam_id)
    # Create a Test wrapping this archive exam
    test, created = Test.objects.get_or_create(
        archive_exam=exam,
        defaults={
            'title': exam.title,
            'test_type': 'arhiva',
            'duration_minutes': exam.duration_minutes,
        }
    )
    if created:
        test.questions.set(exam.questions.all())
    return redirect('test_take', test_id=test.id)


# ════════════════════════════════════════════
#  TEST GENERATOR (9+9+9)
# ════════════════════════════════════════════
@login_required
def generate_test(request):
    """Generate a simulation test with 9 questions per subject."""
    subjects = Subject.objects.all()
    selected_questions = []

    for subject in subjects:
        qs = list(Question.objects.filter(subject=subject))
        count = min(9, len(qs))
        selected_questions.extend(random.sample(qs, count))

    if len(selected_questions) < 3:
        messages.error(request, 'Nu există suficiente întrebări în baza de date pentru a genera un test.')
        return redirect('dashboard')

    test = Test.objects.create(
        title=f'Simulare – {timezone.now().strftime("%d.%m.%Y %H:%M")}',
        test_type='simulare',
        duration_minutes=180,
    )
    test.questions.set(selected_questions)
    return redirect('test_take', test_id=test.id)


# ════════════════════════════════════════════
#  TAKE TEST
# ════════════════════════════════════════════
@login_required
def test_take(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    questions = test.questions.select_related('subject', 'topic').all()

    # Group questions by subject for display
    math_qs = [q for q in questions if q.subject.name == 'matematica']
    info_qs = [q for q in questions if q.subject.name == 'informatica']
    phys_qs = [q for q in questions if q.subject.name == 'fizica']

    if request.method == 'POST':
        attempt = TestAttempt.objects.create(user=request.user, test=test)
        answers = {}
        for q in questions:
            key = f'question_{q.id}'
            answers[str(q.id)] = request.POST.get(key, '')
        attempt.answers = answers
        attempt.save()
        attempt.compute_scores()
        return redirect('test_results', attempt_id=attempt.id)

    context = {
        'test': test,
        'math_qs': math_qs,
        'info_qs': info_qs,
        'phys_qs': phys_qs,
        'duration_seconds': test.duration_minutes * 60,
    }
    return render(request, 'grile/test_take.html', context)


# ════════════════════════════════════════════
#  TEST RESULTS
# ════════════════════════════════════════════
@login_required
def test_results(request, attempt_id):
    attempt = get_object_or_404(TestAttempt, id=attempt_id, user=request.user)
    questions = attempt.test.questions.select_related('subject', 'topic').all()

    results = []
    for q in questions:
        given = attempt.answers.get(str(q.id), '')
        results.append({
            'question': q,
            'given': given,
            'correct': given == q.correct_answer,
        })

    context = {
        'attempt': attempt,
        'results': results,
    }
    return render(request, 'grile/test_results.html', context)


# ════════════════════════════════════════════
#  RESOURCES
# ════════════════════════════════════════════
@login_required
def resource_library(request):
    subject_filter = request.GET.get('subject', '')
    resources = Resource.objects.select_related('subject').all()
    if subject_filter:
        resources = resources.filter(subject__name=subject_filter)
    subjects = Subject.objects.all()
    context = {
        'resources': resources,
        'subjects': subjects,
        'subject_filter': subject_filter,
    }
    return render(request, 'grile/resource_library.html', context)
