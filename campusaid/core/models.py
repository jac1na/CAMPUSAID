

# Create your models here.

# core/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg, Count
from django.utils import timezone
import uuid

class CustomUser(AbstractUser):
    """Extended User model with college-specific fields"""
    
    email = models.EmailField(unique=True)
    college_name = models.CharField(max_length=255, default='')
    phone_number = models.CharField(max_length=15, blank=True)
    bio = models.TextField(blank=True, max_length=500)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    is_email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_full_name() or self.username}"
    
    @property
    def total_credits_earned(self):
        """Total credits earned by helping others"""
        sessions = HelpSession.objects.filter(helper=self, status='completed')
        total = sum(session.hours_spent for session in sessions)
        return total
    
    @property
    def total_credits_spent(self):
        """Total credits spent by getting help"""
        sessions = HelpSession.objects.filter(seeker=self, status='completed')
        total = sum(session.hours_spent for session in sessions)
        return total
    
    @property
    def current_balance(self):
        """Current credit balance"""
        earned = self.total_credits_earned
        spent = self.total_credits_spent
        return earned - spent
    
    @property
    def average_rating(self):
        """Average rating from peer reviews"""
        reviews = Review.objects.filter(reviewed_user=self)
        if reviews.exists():
            return reviews.aggregate(Avg('rating'))['rating__avg']
        return 0
    
    @property
    def total_hours_contributed(self):
        """Total hours contributed by helping others"""
        return self.total_credits_earned


class Skill(models.Model):
    """Skills that users can offer"""
    
    CATEGORY_CHOICES = [
        ('programming', 'Programming'),
        ('mathematics', 'Mathematics'),
        ('science', 'Science'),
        ('languages', 'Languages'),
        ('writing', 'Writing & Documentation'),
        ('design', 'Design'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='offered_skills')
    skill_name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='other')
    description = models.TextField(blank=True)
    hours_offered = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    hourly_credits = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.skill_name}"


class HelpRequest(models.Model):
    """Help requests from students"""
    
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('accepted', 'Accepted'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    seeker = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='help_requests')
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=50, default='other')
    description = models.TextField()
    hours_needed = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    credits_offered = models.IntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    helper = models.ForeignKey(
        CustomUser, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='accepted_help_requests'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.seeker.username}"
    
    def accept_request(self, helper):
        """Accept a help request"""
        if self.status != 'open':
            raise ValueError("This request has already been accepted or closed")
        self.helper = helper
        self.status = 'accepted'
        self.accepted_at = timezone.now()
        self.save()
    
    def complete_request(self):
        """Mark request as completed"""
        if self.status != 'accepted':
            raise ValueError("Request must be accepted before completion")
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()


class HelpSession(models.Model):
    """Completed help sessions with credit exchange"""
    
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('disputed', 'Disputed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    help_request = models.OneToOneField(HelpRequest, on_delete=models.CASCADE, related_name='session')
    helper = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='help_sessions_given')
    seeker = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='help_sessions_received')
    hours_spent = models.IntegerField(validators=[MinValueValidator(1)])
    credits_exchanged = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    notes = models.TextField(blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-started_at']
    
    def __str__(self):
        return f"Session: {self.helper.username} helping {self.seeker.username}"
    
    def complete_session(self):
        """Complete a help session"""
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()


class Review(models.Model):
    """Peer reviews and ratings"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.OneToOneField(HelpSession, on_delete=models.CASCADE, related_name='review')
    reviewer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reviews_given')
    reviewed_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reviews_received')
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True, max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('session', 'reviewer')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.reviewer.username} → {self.reviewed_user.username}: {self.rating}★"


class TimeCredit(models.Model):
    """Time credit wallet tracking"""
    
    TRANSACTION_TYPE_CHOICES = [
        ('earned', 'Earned'),
        ('spent', 'Spent'),
        ('refunded', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='wallet')
    balance = models.IntegerField(default=0)
    total_earned = models.IntegerField(default=0)
    total_spent = models.IntegerField(default=0)
    last_transaction_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Time Credits"
    
    def __str__(self):
        return f"{self.user.username} - Balance: {self.balance} Credits"
    
    def add_credits(self, amount, description=""):
        """Add credits to wallet"""
        self.balance += amount
        self.total_earned += amount
        self.last_transaction_at = timezone.now()
        self.save()
        
        Transaction.objects.create(
            user=self.user,
            transaction_type='earned',
            amount=amount,
            description=description
        )
    
    def deduct_credits(self, amount, description=""):
        """Deduct credits from wallet"""
        if self.balance < amount:
            raise ValueError("Insufficient credits")
        self.balance -= amount
        self.total_spent += amount
        self.last_transaction_at = timezone.now()
        self.save()
        
        Transaction.objects.create(
            user=self.user,
            transaction_type='spent',
            amount=amount,
            description=description
        )


class Transaction(models.Model):
    """Transaction history"""
    
    TRANSACTION_TYPE_CHOICES = [
        ('earned', 'Earned'),
        ('spent', 'Spent'),
        ('refunded', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    amount = models.IntegerField()
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.transaction_type}: {self.amount} credits"


class Message(models.Model):
    """Simple chat messages tied to a HelpSession"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey('HelpSession', on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='messages')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Message by {self.sender.username} on {self.created_at:%Y-%m-%d %H:%M}" 