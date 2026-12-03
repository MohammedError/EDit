from django.contrib import admin

from .models import Branch, Department, Employee, EmployeeGroup

admin.site.register([Department, Branch, EmployeeGroup])


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "preferred_language", "department", "branch", "employment_status", "email_status")
    list_filter = ("preferred_language", "employment_status", "email_status", "department", "branch")
    search_fields = ("full_name", "email")
