# core/views.py
from .  import models
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import Q, Avg, Sum
from django.utils import timezone

from core.models import (
    CustomUser, Skill, HelpRequest, HelpSession, 
    Review, TimeCredit, Transaction
)
from core.forms import (
    CustomUserCreationForm, CustomUserChangeForm, SkillOfferForm,
    HelpRequestForm, ReviewForm, SearchForm
)


# Authentication Views

def register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            # Save user using the form.save() helper so password hashing runs
            user = form.save()

            # Create wallet for new user
            TimeCredit.objects.create(user=user)
            
            messages.success(request, "Registration successful! Please log in.")
            return redirect('core:login')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'register.html', {'form': form})


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        identifier = request.POST.get('username')
        password = request.POST.get('password')

        # Try authenticating by username first
        user = authenticate(request, username=identifier, password=password)

        # If that fails and identifier looks like an email, try resolving user by email
        if user is None and identifier and '@' in identifier:
            try:
                user_obj = CustomUser.objects.get(email__iexact=identifier)
                user = authenticate(request, username=user_obj.username, password=password)
            except CustomUser.DoesNotExist:
                user = None

        if user is not None:
            login(request, user)
            return redirect('core:dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    
    return render(request, 'login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('core:index')


# Dashboard Views

def index(request):
    """Home page"""
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    
    trending_skills = Skill.objects.filter(is_active=True).order_by('-created_at')[:6]
    total_users = CustomUser.objects.count()
    total_credits_exchanged = Transaction.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    context = {
        'trending_skills': trending_skills,
        'total_users': total_users,
        'total_credits': total_credits_exchanged,
    }
    
    return render(request, 'index.html', context)


@login_required
def dashboard(request):
    """Main dashboard view"""
    user = request.user
    
    # Get user statistics
    open_requests = HelpRequest.objects.filter(
        seeker=user, 
        status='open'
    ).count()
    
    accepted_requests = HelpRequest.objects.filter(
        helper=user,
        status='accepted'
    ).count()
    
    # Get recent help sessions
    recent_sessions = HelpSession.objects.filter(
        Q(helper=user) | Q(seeker=user)
    ).order_by('-started_at')[:5]
    
    # Get trending skills
    trending_skills = Skill.objects.filter(is_active=True).order_by('-created_at')[:3]
    
    # Get user's wallet
    wallet, created = TimeCredit.objects.get_or_create(user=user)
    
    context = {
        'user': user,
        'wallet': wallet,
        'open_requests': open_requests,
        'accepted_requests': accepted_requests,
        'recent_sessions': recent_sessions,
        'trending_skills': trending_skills,
        'average_rating': user.average_rating,
        'total_hours': user.total_hours_contributed,
    }
    
    return render(request, 'dashboard.html', context)


# Skill Views

@login_required
def share_skills(request):
    """Post a skill offer"""
    if request.method == 'POST':
        form = SkillOfferForm(request.POST)
        if form.is_valid():
            skill = form.save(commit=False)
            skill.user = request.user
            skill.save()
            messages.success(request, "Skill posted successfully!")
            return redirect('core:my_skills')
    else:
        form = SkillOfferForm()
    
    return render(request, 'share_skills.html', {'form': form})


@login_required
def my_skills(request):
    """View user's posted skills"""
    skills = request.user.offered_skills.all()
    return render(request, 'my_skills.html', {'skills': skills})


@login_required
def edit_skill(request, skill_id):
    """Edit a posted skill"""
    skill = get_object_or_404(Skill, id=skill_id, user=request.user)
    
    if request.method == 'POST':
        form = SkillOfferForm(request.POST, instance=skill)
        if form.is_valid():
            form.save()
            messages.success(request, "Skill updated!")
            return redirect('core:my_skills')
    else:
        form = SkillOfferForm(instance=skill)
    
    return render(request, 'edit_skill.html', {'form': form, 'skill': skill})


@login_required
def delete_skill(request, skill_id):
    """Delete a posted skill"""
    skill = get_object_or_404(Skill, id=skill_id, user=request.user)
    skill.delete()
    messages.success(request, "Skill deleted!")
    return redirect('core:my_skills')


# Help Request Views

@login_required
def get_assistance(request):
    """Request help"""
    if request.method == 'POST':
        form = HelpRequestForm(request.POST)
        if form.is_valid():
            help_req = form.save(commit=False)
            help_req.seeker = request.user
            help_req.save()
            messages.success(request, "Help request posted!")
            return redirect('core:my_requests')
    else:
        form = HelpRequestForm()
    
    return render(request, 'get_assistance.html', {'form': form})


@login_required
def my_requests(request):
    """View user's help requests"""
    requests = request.user.help_requests.all()
    return render(request, 'help_requests.html', {'help_requests': requests})


@login_required
def browse_requests(request):
    """Browse available help requests"""
    help_requests = HelpRequest.objects.filter(status='open').exclude(seeker=request.user)
    
    # Search and filter
    query = request.GET.get('q', '')
    if query:
        help_requests = help_requests.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query)
        )
    
    context = {
        'help_requests': help_requests,
        'query': query,
    }
    
    return render(request, 'browse_requests.html', context)


@login_required
def help_request_detail(request, request_id):
    """Show details for a single help request"""
    help_req = get_object_or_404(HelpRequest, id=request_id)

    can_accept = help_req.status == 'open' and help_req.seeker != request.user

    context = {
        'help_request': help_req,
        'can_accept': can_accept,
    }

    return render(request, 'help_request_detail.html', context)


@login_required
def accept_help_request(request, request_id):
    """Accept a help request"""
    help_req = get_object_or_404(HelpRequest, id=request_id)
    
    if help_req.status != 'open':
        messages.error(request, "This request is no longer available.")
        return redirect('core:browse_requests')
    
    help_req.accept_request(request.user)
    
    # Create help session
    session = HelpSession.objects.create(
        help_request=help_req,
        helper=request.user,
        seeker=help_req.seeker,
        hours_spent=help_req.hours_needed,
        credits_exchanged=help_req.credits_offered,
    )

    messages.success(request, "You've accepted this help request!")
    return redirect('core:help_session_detail', session.id)


# Help Session Views

@login_required
def my_help_sessions(request):
    """View user's help sessions"""
    given_sessions = HelpSession.objects.filter(helper=request.user).order_by('-started_at')
    received_sessions = HelpSession.objects.filter(seeker=request.user).order_by('-started_at')
    
    context = {
        'given_sessions': given_sessions,
        'received_sessions': received_sessions,
    }
    
    return render(request, 'help_sessions.html', context)


@login_required
def help_session_detail(request, session_id):
    """Show a help session and allow messaging between helper and seeker"""
    session = get_object_or_404(HelpSession, id=session_id)

    # Authorization: only participants can view/post
    if request.user != session.helper and request.user != session.seeker:
        return HttpResponseForbidden("Not authorized")

    from .forms import MessageForm

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.session = session
            msg.sender = request.user
            msg.save()
            return redirect('core:help_session_detail', session.id)
    else:
        form = MessageForm()

    messages_qs = session.messages.all().order_by('created_at')

    # Check if a review already exists for this session
    has_review = Review.objects.filter(session=session).exists()

    context = {
        'session': session,
        'messages': messages_qs,
        'form': form,
        'has_review': has_review,
    }

    return render(request, 'help_session_detail.html', context)


@login_required
def complete_session(request, session_id):
    """Complete a help session"""
    session = get_object_or_404(HelpSession, id=session_id)
    
    # Check authorization
    if request.user != session.helper and request.user != session.seeker:
        return HttpResponseForbidden("Not authorized")
    
    if request.method == 'POST':
        # Perform wallet updates atomically and only mark session completed on success
        helper_wallet = session.helper.wallet
        seeker_wallet = session.seeker.wallet

        try:
            with transaction.atomic():
                # Deduct from seeker first to ensure they have enough credits
                seeker_wallet.deduct_credits(
                    session.credits_exchanged,
                    f"Paid for help: {session.help_request.title}"
                )

                # Add credits to helper
                helper_wallet.add_credits(
                    session.credits_exchanged,
                    f"Completed help session: {session.help_request.title}"
                )

                # Mark session completed only after successful transfer
                session.complete_session()

        except ValueError as e:
            # Likely insufficient credits; show user-friendly message and don't change session status
            messages.error(request, str(e) or "Unable to complete session: insufficient credits.")
            return redirect('core:help_session_detail', session.id)

        messages.success(request, "Session completed!")
        return redirect('core:help_session_detail', session.id)
    
    return render(request, 'complete_session.html', {'session': session})


# Review Views

@login_required
def add_review(request, session_id):
    """Add review for a completed session"""
    session = get_object_or_404(HelpSession, id=session_id, status='completed')
    
    # Only seeker can review helper
    if request.user != session.seeker:
        return HttpResponseForbidden("Not authorized")
    
    if Review.objects.filter(session=session).exists():
        messages.error(request, "You've already reviewed this session.")
        return redirect('core:my_help_sessions')
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.session = session
            review.reviewer = request.user
            review.reviewed_user = session.helper
            review.save()
            messages.success(request, "Review posted!")
            return redirect('core:my_help_sessions')
    else:
        form = ReviewForm()
    
    return render(request, 'add_review.html', {'form': form, 'session': session})


# Profile Views

@login_required
def profile(request, username=None):
    """View user profile"""
    if username:
        user = get_object_or_404(CustomUser, username=username)
    else:
        user = request.user
    
    skills = user.offered_skills.filter(is_active=True)
    reviews = user.reviews_received.all()
    
    # Calculate total sessions
    total_sessions = HelpSession.objects.filter(
        Q(helper=user) | Q(seeker=user), 
        status='completed'
    ).count()
    
    context = {
        'profile_user': user,
        'skills': skills,
        'reviews': reviews,
        'average_rating': user.average_rating,
        'total_hours': user.total_hours_contributed,
        'total_sessions': total_sessions,
        'is_own_profile': user == request.user,
    }
    
    return render(request, 'profile.html', context)


@login_required
def edit_profile(request):
    """Edit user profile"""
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated!")
            return redirect('core:profile')
    else:
        form = CustomUserChangeForm(instance=request.user)
    
    return render(request, 'edit_profile.html', {'form': form})


# Wallet Views

@login_required
def wallet(request):
    """View time credit wallet"""
    user_wallet, created = TimeCredit.objects.get_or_create(user=request.user)
    transactions = request.user.transactions.all()[:20]
    
    context = {
        'wallet': user_wallet,
        'transactions': transactions,
    }
    
    return render(request, 'wallet.html', context)


# Search Views

def search(request):
    """Search skills and help"""
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    search_type = request.GET.get('type', 'skills')
    
    if search_type == 'requests':
        results = HelpRequest.objects.filter(status='open')
        if query:
            results = results.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
    else:
        results = Skill.objects.filter(is_active=True)
        if query:
            results = results.filter(
                Q(skill_name__icontains=query) | 
                Q(description__icontains=query)
            )
        if category:
            results = results.filter(category=category)
    
    context = {
        'results': results,
        'query': query,
        'category': category,
        'search_type': search_type,
    }
    
    return render(request, 'search_results.html', context)