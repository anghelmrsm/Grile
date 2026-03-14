import json
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


# ─────────────────────────────────────────────
# Custom User
# ─────────────────────────────────────────────
class CustomUser(AbstractUser):
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    total_tests_taken = models.PositiveIntegerField(default=0)
    score_math = models.FloatField(default=0.0)      # average % correct in Matematică
    score_info = models.FloatField(default=0.0)      # average % correct in Informatică
    score_physics = models.FloatField(default=0.0)   # average % correct in Fizică

    class Meta:
        verbose_name = 'Utilizator'
        verbose_name_plural = 'Utilizatori'

    def __str__(self):
        return self.username


# ─────────────────────────────────────────────
# Subject & Topic
# ─────────────────────────────────────────────
class Subject(models.Model):
    SUBJECT_CHOICES = [
        ('matematica', 'Matematică'),
        ('informatica', 'Informatică'),
        ('fizica', 'Fizică'),
    ]
    name = models.CharField(max_length=20, choices=SUBJECT_CHOICES, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='bi-book')  # Bootstrap icon class

    class Meta:
        verbose_name = 'Materie'
        verbose_name_plural = 'Materii'

    def __str__(self):
        return self.get_name_display()


class Topic(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='topics')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Capitol'
        verbose_name_plural = 'Capitole'
        ordering = ['order', 'name']

    def __str__(self):
        return f'{self.subject} – {self.name}'


# ─────────────────────────────────────────────
# Question
# ─────────────────────────────────────────────
class Question(models.Model):
    DIFFICULTY_CHOICES = [
        ('usor', 'Ușor'),
        ('mediu', 'Mediu'),
        ('greu', 'Greu'),
    ]

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='questions')
    topic = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True, blank=True, related_name='questions')
    content = models.TextField(help_text='Conținutul întrebării (suportă LaTeX: $formula$)')
    # Options stored as JSON list: ["A. ...", "B. ...", "C. ...", "D. ..."]
    options = models.JSONField(default=list, help_text='Lista de variante JSON: ["A. text", "B. text", ...]')
    correct_answer = models.CharField(max_length=1, help_text='Litera răspunsului corect: A, B, C sau D')
    explanation = models.TextField(blank=True, help_text='Explicație detaliată (suportă LaTeX)')
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='mediu')
    year = models.PositiveIntegerField(null=True, blank=True, help_text='Anul apariției în subiect real')
    source = models.CharField(max_length=100, blank=True, help_text='Ex: ATM 2023, AFA 2024')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Întrebare'
        verbose_name_plural = 'Întrebări'

    def __str__(self):
        return f'[{self.subject}] {self.content[:60]}...'

    def get_options_list(self):
        if isinstance(self.options, list):
            return self.options
        return json.loads(self.options)


# ─────────────────────────────────────────────
# Archive Exam (Subiect real)
# ─────────────────────────────────────────────
class ArchiveExam(models.Model):
    title = models.CharField(max_length=200, help_text='Ex: ATM – Sesiunea Iulie 2023')
    academy = models.CharField(max_length=100, help_text='Ex: Academia Tehnică Militară')
    year = models.PositiveIntegerField()
    session = models.CharField(max_length=50, blank=True, help_text='Ex: Iulie, Septembrie')
    questions = models.ManyToManyField(Question, related_name='archive_exams', blank=True)
    duration_minutes = models.PositiveIntegerField(default=180)

    class Meta:
        verbose_name = 'Subiect Arhivă'
        verbose_name_plural = 'Subiecte Arhivă'
        ordering = ['-year', 'title']

    def __str__(self):
        return f'{self.title} ({self.year})'


# ─────────────────────────────────────────────
# Test (Simulation / Generated)
# ─────────────────────────────────────────────
class Test(models.Model):
    TEST_TYPE_CHOICES = [
        ('simulare', 'Simulare Generată'),
        ('arhiva', 'Subiect Arhivă'),
        ('capitol', 'Test pe Capitol'),
    ]

    title = models.CharField(max_length=200)
    test_type = models.CharField(max_length=20, choices=TEST_TYPE_CHOICES, default='simulare')
    questions = models.ManyToManyField(Question, related_name='tests')
    duration_minutes = models.PositiveIntegerField(default=180)
    archive_exam = models.ForeignKey(ArchiveExam, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Test'
        verbose_name_plural = 'Teste'

    def __str__(self):
        return self.title

    @property
    def total_questions(self):
        return self.questions.count()


# ─────────────────────────────────────────────
# Test Attempt (user session)
# ─────────────────────────────────────────────
class TestAttempt(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='attempts')
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='attempts')
    # answers stored as JSON: {"question_id": "A", ...}
    answers = models.JSONField(default=dict)
    score = models.FloatField(default=0.0)           # percentage 0-100
    score_math = models.FloatField(default=0.0)
    score_info = models.FloatField(default=0.0)
    score_physics = models.FloatField(default=0.0)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Tentativă Test'
        verbose_name_plural = 'Tentative Teste'
        ordering = ['-started_at']

    def __str__(self):
        return f'{self.user} – {self.test} ({self.score:.1f}%)'

    def compute_scores(self):
        """Compute scores per subject and overall, save to user profile."""
        from django.utils import timezone

        correct_math = correct_info = correct_physics = 0
        total_math = total_info = total_physics = 0

        for question in self.test.questions.select_related('subject').all():
            given = self.answers.get(str(question.id), '')
            subj = question.subject.name
            if subj == 'matematica':
                total_math += 1
                if given == question.correct_answer:
                    correct_math += 1
            elif subj == 'informatica':
                total_info += 1
                if given == question.correct_answer:
                    correct_info += 1
            elif subj == 'fizica':
                total_physics += 1
                if given == question.correct_answer:
                    correct_physics += 1

        self.score_math = (correct_math / total_math * 100) if total_math else 0
        self.score_info = (correct_info / total_info * 100) if total_info else 0
        self.score_physics = (correct_physics / total_physics * 100) if total_physics else 0
        total = total_math + total_info + total_physics
        correct = correct_math + correct_info + correct_physics
        self.score = (correct / total * 100) if total else 0
        self.is_completed = True
        self.finished_at = timezone.now()
        self.save()

        # Update user averages
        user = self.user
        attempts = TestAttempt.objects.filter(user=user, is_completed=True)
        user.total_tests_taken = attempts.count()
        user.score_math = attempts.exclude(score_math=0).values_list('score_math', flat=True)
        user.score_info = attempts.exclude(score_info=0).values_list('score_info', flat=True)
        user.score_physics = attempts.exclude(score_physics=0).values_list('score_physics', flat=True)

        def avg(qs):
            lst = list(qs)
            return sum(lst) / len(lst) if lst else 0.0

        user.score_math = avg(attempts.values_list('score_math', flat=True))
        user.score_info = avg(attempts.values_list('score_info', flat=True))
        user.score_physics = avg(attempts.values_list('score_physics', flat=True))
        user.save()


# ─────────────────────────────────────────────
# Resource (PDF Library)
# ─────────────────────────────────────────────
class Resource(models.Model):
    RESOURCE_TYPE_CHOICES = [
        ('programa', 'Programă Oficială'),
        ('teorie', 'Material Teoretic'),
        ('formule', 'Fișă de Formule'),
        ('altele', 'Altele'),
    ]

    title = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True, related_name='resources')
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPE_CHOICES, default='teorie')
    file = models.FileField(upload_to='resources/')
    description = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Resursă'
        verbose_name_plural = 'Resurse'
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.title
