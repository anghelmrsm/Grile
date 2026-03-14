from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, Subject, Topic, Question,
    ArchiveExam, Test, TestAttempt, Resource
)


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Progres', {'fields': ('score_math', 'score_info', 'score_physics', 'total_tests_taken', 'bio', 'avatar')}),
    )
    list_display = ('username', 'email', 'total_tests_taken', 'score_math', 'score_info', 'score_physics')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('name', 'subject', 'order')
    list_filter = ('subject',)
    ordering = ('subject', 'order')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('short_content', 'subject', 'topic', 'difficulty', 'correct_answer', 'source', 'year')
    list_filter = ('subject', 'difficulty', 'topic')
    search_fields = ('content', 'source')

    def short_content(self, obj):
        return obj.content[:80]
    short_content.short_description = 'Conținut'


@admin.register(ArchiveExam)
class ArchiveExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'academy', 'year', 'session')
    filter_horizontal = ('questions',)
    list_filter = ('year', 'academy')


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ('title', 'test_type', 'total_questions', 'duration_minutes', 'created_at')
    filter_horizontal = ('questions',)


@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'test', 'score', 'score_math', 'score_info', 'score_physics', 'is_completed', 'started_at')
    list_filter = ('is_completed', 'test__test_type')
    readonly_fields = ('started_at', 'finished_at', 'answers')


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'resource_type', 'uploaded_at')
    list_filter = ('subject', 'resource_type')
