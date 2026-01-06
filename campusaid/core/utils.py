from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from core.models import CustomUser, Skill, HelpRequest, HelpSession, Review, TimeCredit, Transaction


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """Admin interface for CustomUser"""
    list_display = ('username', 'email', 'college_name', 'current_balance_display', 'is_active', 'is_email_verified')
    list_filter = ('is_active', 'is_email_verified', 'created_at')
    search_fields = ('username', 'email', 'college_name')
    readonly_fields = ('created_at', 'updated_at', 'current_balance', 'average_rating', 'total_hours_contributed')
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('College Information', {
            'fields': ('college_name', 'bio', 'phone_number', 'profile_picture', 'is_email_verified')
        }),
        ('Statistics', {
            'fields': ('current_balance', 'average_rating', 'total_hours_contributed', 'created_at', 'updated_at')
        }),
    )
    
    def current_balance_display(self, obj):
        """Display current balance with color coding"""
        balance = obj.current_balance
        color = 'green' if balance >= 0 else 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} Credits</span>',
            color,
            balance
        )
    current_balance_display.short_description = 'Balance'


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    """Admin interface for Skills"""
    list_display = ('skill_name', 'user', 'category', 'hours_offered', 'is_active', 'created_at')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('skill_name', 'user__username', 'description')
    readonly_fields = ('created_at', 'updated_at', 'id')
    
    fieldsets = (
        ('Skill Information', {
            'fields': ('id', 'user', 'skill_name', 'category', 'description')
        }),
        ('Availability', {
            'fields': ('hours_offered', 'hourly_credits', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Filter skills by user if not superuser"""
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            qs = qs.filter(user=request.user)
        return qs


@admin.register(HelpRequest)
class HelpRequestAdmin(admin.ModelAdmin):
    """Admin interface for Help Requests"""
    list_display = ('title', 'seeker', 'helper_display', 'status_display', 'hours_needed', 'created_at')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('title', 'description', 'seeker__username', 'helper__username')
    readonly_fields = ('created_at', 'accepted_at', 'completed_at', 'updated_at', 'id')
    
    fieldsets = (
        ('Request Information', {
            'fields': ('id', 'title', 'category', 'description')
        }),
        ('Participants', {
            'fields': ('seeker', 'helper')
        }),
        ('Details', {
            'fields': ('hours_needed', 'credits_offered', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'accepted_at', 'completed_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def helper_display(self, obj):
        """Display helper username or 'Unassigned'"""
        if obj.helper:
            return format_html(
                '<a href="/admin/core/customuser/{}/change/">{}</a>',
                obj.helper.id,
                obj.helper.username
            )
        return format_html('<span style="color: red;">Unassigned</span>')
    helper_display.short_description = 'Helper'
    
    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'open': '#2196F3',
            'accepted': '#4CAF50',
            'completed': '#8BC34A',
            'cancelled': '#F44336',
        }
        color = colors.get(obj.status, '#999')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_display.short_description = 'Status'


@admin.register(HelpSession)
class HelpSessionAdmin(admin.ModelAdmin):
    """Admin interface for Help Sessions"""
    list_display = ('id_short', 'helper', 'seeker', 'status_display', 'hours_spent', 'credits_exchanged', 'started_at')
    list_filter = ('status', 'started_at')
    search_fields = ('helper__username', 'seeker__username')
    readonly_fields = ('started_at', 'completed_at', 'id')
    
    fieldsets = (
        ('Session Information', {
            'fields': ('id', 'help_request', 'helper', 'seeker')
        }),
        ('Details', {
            'fields': ('hours_spent', 'credits_exchanged', 'status', 'notes')
        }),
        ('Timestamps', {
            'fields': ('started_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )
    
    def id_short(self, obj):
        """Display shortened ID"""
        return str(obj.id)[:8]
    id_short.short_description = 'ID'
    
    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'in_progress': '#FF9800',
            'completed': '#4CAF50',
            'disputed': '#F44336',
        }
        color = colors.get(obj.status, '#999')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_display.short_description = 'Status'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin interface for Reviews"""
    list_display = ('reviewed_user', 'reviewer', 'rating_stars', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('reviewed_user__username', 'reviewer__username', 'comment')
    readonly_fields = ('created_at', 'id')
    
    fieldsets = (
        ('Review Information', {
            'fields': ('id', 'session', 'reviewer', 'reviewed_user')
        }),
        ('Review Content', {
            'fields': ('rating', 'comment')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def rating_stars(self, obj):
        """Display rating as stars"""
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color: #FFC107; font-size: 1.2em;">{}</span>',
            stars
        )
    rating_stars.short_description = 'Rating'


@admin.register(TimeCredit)
class TimeCreditAdmin(admin.ModelAdmin):
    """Admin interface for Time Credit Wallets"""
    list_display = ('user', 'balance_display', 'total_earned', 'total_spent', 'last_transaction_at')
    list_filter = ('last_transaction_at',)
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('last_transaction_at',)
    
    fieldsets = (
        ('Wallet Owner', {
            'fields': ('user',)
        }),
        ('Credit Balance', {
            'fields': ('balance', 'total_earned', 'total_spent')
        }),
        ('Activity', {
            'fields': ('last_transaction_at',),
            'classes': ('collapse',)
        }),
    )
    
    def balance_display(self, obj):
        """Display balance with color coding"""
        color = 'green' if obj.balance >= 0 else 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.balance
        )
    balance_display.short_description = 'Current Balance'


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """Admin interface for Transaction History"""
    list_display = ('user', 'transaction_type_display', 'amount_display', 'description', 'created_at')
    list_filter = ('transaction_type', 'created_at')
    search_fields = ('user__username', 'description')
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('Transaction Information', {
            'fields': ('user', 'transaction_type', 'amount', 'description')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def transaction_type_display(self, obj):
        """Display transaction type with color coding"""
        colors = {
            'earned': '#4CAF50',
            'spent': '#FF9800',
            'refunded': '#2196F3',
        }
        color = colors.get(obj.transaction_type, '#999')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_transaction_type_display()
        )
    transaction_type_display.short_description = 'Type'
    
    def amount_display(self, obj):
        """Display amount with sign"""
        icon = '+' if obj.transaction_type == 'earned' else '-'
        color = 'green' if obj.transaction_type == 'earned' else 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}{}</span>',
            color,
            icon,
            obj.amount
        )
    amount_display.short_description = 'Amount'


# Customize admin site
admin.site.site_header = "CampusAid Administration"
admin.site.site_title = "CampusAid Admin Portal"
admin.site.index_title = "Welcome to CampusAid Admin"


# core/utils.py

from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from core.models import TimeCredit, Transaction

def send_welcome_email(user):
    """Send welcome email to new user"""
    subject = "Welcome to CampusAid!"
    
    context = {
        'user_name': user.get_full_name() or user.username,
        'college_name': user.college_name,
    }
    
    html_message = render_to_string('email/welcome.html', context)
    
    send_mail(
        subject,
        f"Welcome {user.get_full_name()}! You're now part of CampusAid.",
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        html_message=html_message,
        fail_silently=True,
    )


def send_request_notification(request, helper):
    """Notify user of new help request"""
    subject = f"New Help Request: {request.title}"
    
    context = {
        'helper_name': helper.get_full_name() or helper.username,
        'request_title': request.title,
        'request_credits': request.credits_offered,
        'request_url': f"http://localhost:8000/request/{request.id}/accept/",
    }
    
    html_message = render_to_string('email/request_notification.html', context)
    
    send_mail(
        subject,
        f"A new help request is available: {request.title}",
        settings.DEFAULT_FROM_EMAIL,
        [helper.email],
        html_message=html_message,
        fail_silently=True,
    )


def validate_college_email(email, domain=None):
    """Validate college email domain"""
    if domain is None:
        domain = settings.COLLEGE_EMAIL_DOMAIN
    
    allowed_domains = ['.edu', '.ac.in', '.college.edu']
    
    for allowed_domain in allowed_domains:
        if email.lower().endswith(allowed_domain):
            return True
    
    return False


def get_user_recommendations(user):
    """Get skill recommendations based on user activity"""
    from core.models import Skill
    
    # Get skills requested by similar users
    user_requests = user.help_requests.values_list('category', flat=True)
    
    recommended_skills = Skill.objects.filter(
        category__in=user_requests,
        is_active=True
    ).exclude(
        user=user
    ).distinct()[:6]
    
    return recommended_skills


def calculate_user_level(user):
    """Calculate user level based on contributions"""
    earned = user.total_credits_earned
    
    if earned >= 100:
        return 'Diamond'
    elif earned >= 50:
        return 'Gold'
    elif earned >= 25:
        return 'Silver'
    elif earned >= 10:
        return 'Bronze'
    else:
        return 'Newbie'


def get_leaderboard(limit=10):
    """Get top contributors leaderboard"""
    from django.db.models import Count, Q
    
    users = CustomUser.objects.annotate(
        help_given=Count('help_sessions_given', filter=Q(help_sessions_given__status='completed'))
    ).order_by('-help_given')[:limit]
    
    return users