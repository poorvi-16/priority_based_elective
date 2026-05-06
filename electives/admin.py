from django.contrib import admin, messages
from django.utils import timezone

from .models import Allotment, Elective, ElectivePreference, Result, StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("usn", "name", "branch", "cgpa", "semester")
    search_fields = ("usn", "user__username", "user__first_name", "user__last_name")
    list_filter = ("branch", "semester")

    @admin.display(description="Name")
    def name(self, obj):
        return obj.user.get_full_name() or obj.user.username


@admin.register(Elective)
class ElectiveAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "faculty", "total_seats", "confirmed_count", "waitlisted_count", "is_active")
    search_fields = ("code", "name", "faculty")
    list_filter = ("is_active",)


@admin.register(ElectivePreference)
class ElectivePreferenceAdmin(admin.ModelAdmin):
    list_display = ("student", "elective", "rank", "submitted_at")
    list_filter = ("rank", "elective")
    search_fields = ("student__usn", "student__user__username", "elective__code", "elective__name")


@admin.action(description="Force CONFIRM selected allotments")
def force_confirm_selected(modeladmin, request, queryset):
    updated = queryset.update(
        status="CONFIRMED",
        is_admin_override=True,
        popup_shown=False,
        pending_choice=False,
        waitlist_position=None,
        admin_note=f"Force confirmed by admin on {timezone.now().strftime('%Y-%m-%d %H:%M')}",
    )
    modeladmin.message_user(request, f"{updated} allotment(s) force confirmed.", messages.SUCCESS)


@admin.register(Allotment)
class AllotmentAdmin(admin.ModelAdmin):
    actions = [force_confirm_selected]
    list_display = (
        "student",
        "elective",
        "status",
        "preference_rank_given",
        "waitlist_position",
        "is_admin_override",
        "allotted_at",
    )
    list_filter = ("status", "elective", "is_admin_override", "student__branch")
    search_fields = ("student__usn", "student__user__username", "elective__code", "elective__name")


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ("usn", "student_name", "branch", "subject", "marks", "grade", "uploaded_at")
    search_fields = ("usn", "student_name", "subject")
    list_filter = ("branch", "grade", "subject")
