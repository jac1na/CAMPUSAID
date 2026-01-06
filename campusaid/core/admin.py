# from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import (
    CustomUser,
    Skill,
    HelpRequest,
    HelpSession,
    Review,
    TimeCredit,
    Transaction
)

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'college_name', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'college_name')
    list_filter = ('is_staff', 'is_active')

admin.site.register(Skill)
admin.site.register(HelpRequest)
admin.site.register(HelpSession)
admin.site.register(Review)
admin.site.register(TimeCredit)
admin.site.register(Transaction)


