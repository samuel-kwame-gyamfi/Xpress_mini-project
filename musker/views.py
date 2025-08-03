from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Profile, Meep, Comment, UserLevel, Achievement, UserAchievement, UserActivity, ContentAnalytics
from .forms import MeepForm, SignUpForm, ProfilePicForm, CommentForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Count, Q, Avg
from django.utils import timezone
from datetime import datetime, timedelta
import json

def home(request):
    form = MeepForm(request.POST or None)
    if request.user.is_authenticated:
        if request.method == "POST" and form.is_valid():
            meep = form.save(commit=False)
            meep.user = request.user
            meep.save()
            
            # Log activity and award points
            log_user_activity(request.user, 'post', {'meep_id': meep.id})
            
            messages.success(request, "Your Meep Has Been Posted!")
            return redirect('home')

    meeps = Meep.objects.all().order_by("-created_at")
    # Get comment counts for each meep
    for meep in meeps:
        meep.comment_count = meep.comments.count()
    
    context = {"meeps": meeps}
    if request.user.is_authenticated:
        context["form"] = form
    return render(request, 'home.html', context)

def profile_list(request):
    if request.user.is_authenticated:
        profiles = Profile.objects.exclude(user=request.user)
        return render(request, 'profile_list.html', {"profiles": profiles})
    messages.error(request, "You Must Be Logged In To View This Page...")
    return redirect('home')

# UPDATED: Changed to accept username instead of pk
def follow(request, username):
    if request.user.is_authenticated:
        profile_user = get_object_or_404(User, username=username)
        profile = get_object_or_404(Profile, user=profile_user)
        request.user.profile.follows.add(profile)
        messages.success(request, f"You Have Successfully Followed {profile.user.username}")
        return redirect(request.META.get("HTTP_REFERER"))
    messages.error(request, "You Must Be Logged In To View This Page...")
    return redirect('home')

# UPDATED: Changed to accept username instead of pk
def unfollow(request, username):
    if request.user.is_authenticated:
        profile_user = get_object_or_404(User, username=username)
        profile = get_object_or_404(Profile, user=profile_user)
        request.user.profile.follows.remove(profile)
        messages.success(request, f"You Have Successfully Unfollowed {profile.user.username}")
        return redirect(request.META.get("HTTP_REFERER"))
    messages.error(request, "You Must Be Logged In To View This Page...")
    return redirect('home')

def profile(request, username):
    if not request.user.is_authenticated:
        messages.error(request, "You Must Be Logged In To View This Page...")
        return redirect('home')

    # Get user by username, then get their profile
    profile_user = get_object_or_404(User, username=username)
    profile = get_object_or_404(Profile, user=profile_user)
    meeps = Meep.objects.filter(user=profile_user).order_by("-created_at")

    if request.method == "POST":
        # Check if this is a follow/unfollow action
        action = request.POST.get('follow')
        if action:
            if action == "unfollow":
                request.user.profile.follows.remove(profile)
                # Log unfollow activity
                log_user_activity(request.user, 'unfollow', {'target_user': profile.user.username})
            elif action == "follow":
                request.user.profile.follows.add(profile)
                # Log follow activity
                log_user_activity(request.user, 'follow', {'target_user': profile.user.username})
            request.user.profile.save()
        # Handle profile update form
        elif request.user == profile_user:
            # Update user fields
            profile_user.first_name = request.POST.get('first_name', '')
            profile_user.last_name = request.POST.get('last_name', '')
            profile_user.save()
            
            # Update profile fields
            profile.profile_bio = request.POST.get('bio', '')
            profile.facebook_link = request.POST.get('facebook_link', '')
            profile.instagram_link = request.POST.get('instagram_link', '')
            profile.linkedin_link = request.POST.get('linkedin_link', '')
            profile.homepage_link = request.POST.get('homepage_link', '')
            
            # Handle profile image upload
            if 'profile_image' in request.FILES:
                profile.profile_image = request.FILES['profile_image']
            
            profile.save()
            messages.success(request, "Your profile has been updated!")
            return redirect('profile', username=username)

    return render(request, "profile.html", {"page_user": profile_user, "profile": profile, "meeps": meeps})

# UPDATED: Changed to accept username instead of pk
def followers(request, username):
    if request.user.is_authenticated:
        profile_user = get_object_or_404(User, username=username)
        # Check if user is viewing their own followers page
        if request.user == profile_user:
            profile = get_object_or_404(Profile, user=profile_user)
            return render(request, 'followers.html', {"profiles": profile})
        else:
            messages.error(request, "That's Not Your Profile Page...")
            return redirect('home')
    messages.error(request, "You Must Be Logged In To View This Page...")
    return redirect('home')

# UPDATED: Changed to accept username instead of pk
def follows(request, username):
    if request.user.is_authenticated:
        profile_user = get_object_or_404(User, username=username)
        # Check if user is viewing their own follows page
        if request.user == profile_user:
            profile = get_object_or_404(Profile, user=profile_user)
            return render(request, 'follows.html', {"profiles": profile})
        else:
            messages.error(request, "That's Not Your Profile Page...")
            return redirect('home')
    messages.error(request, "You Must Be Logged In To View This Page...")
    return redirect('home')

def login_user(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        
        # Server-side password validation
        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters long.")
            return redirect('login')
            
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, "You Have Been Logged In! Get MEEPING!")
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password. Please try again.")
            return redirect('login')
    return render(request, "login.html", {})

def logout_user(request):
    logout(request)
    messages.success(request, "You Have Been Logged Out. Sorry to Meep You Go...")
    return redirect('home')

def register_user(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "You have successfully registered! Welcome!")
        return redirect('home')
    return render(request, "register.html", {'form': form})

# FIXED: Added missing colon and comma in syntax errors
def update_user(request):
    if not request.user.is_authenticated:
        messages.error(request, "You Must Be Logged In To View That Page...")
        return redirect('home')

    current_user = request.user
    profile_user = get_object_or_404(Profile, user=current_user)
    user_form = SignUpForm(request.POST or None, request.FILES or None, instance=current_user)
    profile_form = ProfilePicForm(request.POST or None, request.FILES or None, instance=profile_user)

    if user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save()
        login(request, current_user)
        messages.success(request, "Your Profile Has Been Updated!")
        return redirect('home')

    return render(request, "update_user.html", {'user_form': user_form, 'profile_form': profile_form})

def meep_like(request, pk):
    if request.user.is_authenticated:
        meep = get_object_or_404(Meep, id=pk)
        if meep.likes.filter(id=request.user.id).exists():
            meep.likes.remove(request.user)
            # Log unlike activity
            log_user_activity(request.user, 'unlike', {'meep_id': meep.id})
        else:
            meep.likes.add(request.user)
            # Log like activity
            log_user_activity(request.user, 'like', {'meep_id': meep.id})
        return redirect(request.META.get("HTTP_REFERER"))
    messages.error(request, "You Must Be Logged In To View That Page...")
    return redirect('home')

def comment_like(request, pk):
    if request.user.is_authenticated:
        comment = get_object_or_404(Comment, id=pk)
        if comment.likes.filter(id=request.user.id).exists():
            comment.likes.remove(request.user)
            # Log comment unlike activity
            log_user_activity(request.user, 'comment_unlike', {'comment_id': comment.id, 'meep_id': comment.meep.id})
        else:
            comment.likes.add(request.user)
            # Log comment like activity
            log_user_activity(request.user, 'comment_like', {'comment_id': comment.id, 'meep_id': comment.meep.id})
        return redirect(request.META.get("HTTP_REFERER"))
    messages.error(request, "You Must Be Logged In To View That Page...")
    return redirect('home')

def share_meep(request, pk):
    if request.user.is_authenticated:
        meep = get_object_or_404(Meep, id=pk)
        
        # Create a new meep that shares the original content
        shared_body = f"Shared from @{meep.user.username}: {meep.body}"
        
        # Check if the shared content would exceed the character limit
        if len(shared_body) > 200:
            # Truncate and add ellipsis
            shared_body = f"Shared from @{meep.user.username}: {meep.body[:180]}..."
        
        # Create the shared meep
        shared_meep = Meep.objects.create(
            user=request.user,
            body=shared_body
        )
        
        # Update analytics for the original meep
        analytics, created = ContentAnalytics.objects.get_or_create(meep=meep)
        analytics.shares += 1
        analytics.save()
        
        # Log share activity
        log_user_activity(request.user, 'share', {'meep_id': meep.id, 'shared_meep_id': shared_meep.id})
        
        messages.success(request, "Meep shared successfully!")
        return redirect('home')
    else:
        messages.error(request, "You Must Be Logged In To Share Meeps...")
        return redirect('home')

def meep_show(request, pk):
    meep = get_object_or_404(Meep, id=pk)
    # Get top-level comments (not replies) and order by creation date
    comments = Comment.objects.filter(meep=meep, parent=None).order_by("-created_at")
    
    # Handle comment form
    if request.method == "POST" and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.meep = meep
            comment.user = request.user
            
            # Check if this is a reply to another comment
            parent_id = request.POST.get('parent_id')
            if parent_id:
                try:
                    parent_comment = Comment.objects.get(id=parent_id, meep=meep)
                    comment.parent = parent_comment
                    activity_type = 'reply'
                except Comment.DoesNotExist:
                    activity_type = 'comment'
            else:
                activity_type = 'comment'
            
            comment.save()
            
            # Log activity and award points
            log_user_activity(request.user, activity_type, {'meep_id': meep.id, 'comment_id': comment.id})
            
            messages.success(request, "Your comment has been posted!")
            return redirect('meep_show', pk=meep.id)
    else:
        form = CommentForm()
    
    context = {
        'meep': meep,
        'comments': comments,
    }
    
    if request.user.is_authenticated:
        context['form'] = form
        
    return render(request, "show_meep.html", context)

def delete_meep(request, pk):
    if not request.user.is_authenticated:
        messages.error(request, "Please Log In To Continue...")
        return redirect('home')

    meep = get_object_or_404(Meep, id=pk)
    if request.user == meep.user:
        meep.delete()
        messages.success(request, "The Meep Has Been Deleted!")
    else:
        messages.error(request, "You Don't Own That Meep!!")
    return redirect(request.META.get("HTTP_REFERER"))

def edit_meep(request, pk):
    if not request.user.is_authenticated:
        messages.error(request, "Please Log In To Continue...")
        return redirect('home')

    meep = get_object_or_404(Meep, id=pk)
    if request.user != meep.user:
        messages.error(request, "You Don't Own That Meep!!")
        return redirect('home')

    form = MeepForm(request.POST or None, instance=meep)
    if request.method == "POST" and form.is_valid():
        updated_meep = form.save(commit=False)
        updated_meep.user = request.user
        updated_meep.save()
        messages.success(request, "Your Meep Has Been Updated!")
        return redirect('home')

    return render(request, "edit_meep.html", {'form': form, 'meep': meep})

def search(request):
    if request.method == "POST":
        search = request.POST['search']
        searched = Meep.objects.filter(body__icontains=search)
        return render(request, 'search.html', {'search': search, 'searched': searched})
    return render(request, 'search.html', {})

def hashtag_feed(request, tag):
    hashtag = tag.lower()
    meeps = Meep.objects.filter(body__icontains=f'#{hashtag}').order_by('-created_at')
    for meep in meeps:
        meep.comment_count = meep.comments.count()
    context = {'hashtag': hashtag, 'meeps': meeps}
    return render(request, 'hashtag_feed.html', context)

# ===== ANALYTICS DASHBOARD VIEWS =====

def analytics_dashboard(request):
    if not request.user.is_authenticated:
        messages.error(request, "You Must Be Logged In To View This Page...")
        return redirect('home')
    
    # Get user's analytics data
    user = request.user
    profile = user.profile
    
    # Basic stats
    total_posts = Meep.objects.filter(user=user).count()
    total_likes_received = sum(meep.likes.count() for meep in Meep.objects.filter(user=user))
    total_comments_received = sum(meep.comments.count() for meep in Meep.objects.filter(user=user))
    total_followers = profile.followed_by.count()
    total_following = profile.follows.count()
    
    # Engagement metrics
    total_engagement = total_likes_received + total_comments_received
    avg_engagement_per_post = total_engagement / total_posts if total_posts > 0 else 0
    
    # Recent activity (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_posts = Meep.objects.filter(user=user, created_at__gte=thirty_days_ago).count()
    recent_likes = sum(meep.likes.count() for meep in Meep.objects.filter(user=user, created_at__gte=thirty_days_ago))
    recent_comments = sum(meep.comments.count() for meep in Meep.objects.filter(user=user, created_at__gte=thirty_days_ago))
    
    # Top performing posts
    top_posts = Meep.objects.filter(user=user).annotate(
        total_engagement=Count('likes') + Count('comments')
    ).order_by('-total_engagement')[:5]
    
    # Activity over time (last 7 days)
    activity_data = []
    for i in range(7):
        date = timezone.now() - timedelta(days=i)
        day_posts = Meep.objects.filter(user=user, created_at__date=date.date()).count()
        day_likes = sum(meep.likes.count() for meep in Meep.objects.filter(user=user, created_at__date=date.date()))
        day_comments = sum(meep.comments.count() for meep in Meep.objects.filter(user=user, created_at__date=date.date()))
        
        activity_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'posts': day_posts,
            'likes': day_likes,
            'comments': day_comments,
        })
    
    activity_data.reverse()  # Show oldest to newest
    
    # Follower growth (last 30 days)
    follower_growth = []
    for i in range(30):
        date = timezone.now() - timedelta(days=i)
        # This is a simplified version - in a real app you'd track follower history
        follower_growth.append({
            'date': date.strftime('%Y-%m-%d'),
            'followers': total_followers,  # Simplified
        })
    
    context = {
        'total_posts': total_posts,
        'total_likes_received': total_likes_received,
        'total_comments_received': total_comments_received,
        'total_followers': total_followers,
        'total_following': total_following,
        'total_engagement': total_engagement,
        'avg_engagement_per_post': round(avg_engagement_per_post, 2),
        'recent_posts': recent_posts,
        'recent_likes': recent_likes,
        'recent_comments': recent_comments,
        'top_posts': top_posts,
        'activity_data': json.dumps(activity_data),
        'follower_growth': json.dumps(follower_growth),
    }
    
    return render(request, 'analytics_dashboard.html', context)

def content_analytics(request, pk):
    if not request.user.is_authenticated:
        messages.error(request, "You Must Be Logged In To View This Page...")
        return redirect('home')
    
    meep = get_object_or_404(Meep, id=pk)
    
    # Check if user owns this post
    if meep.user != request.user:
        messages.error(request, "You can only view analytics for your own posts!")
        return redirect('home')
    
    # Get or create analytics for this post
    analytics, created = ContentAnalytics.objects.get_or_create(meep=meep)
    analytics.update_engagement_rate()
    
    # Get engagement breakdown
    likes_count = meep.likes.count()
    comments_count = meep.comments.count()
    total_engagement = likes_count + comments_count
    
    # Get recent activity
    recent_likes = meep.likes.all()[:10]
    recent_comments = meep.comments.all().order_by('-created_at')[:10]
    
    context = {
        'meep': meep,
        'analytics': analytics,
        'likes_count': likes_count,
        'comments_count': comments_count,
        'total_engagement': total_engagement,
        'recent_likes': recent_likes,
        'recent_comments': recent_comments,
    }
    
    return render(request, 'content_analytics.html', context)

# ===== GAMIFICATION VIEWS =====

def gamification_dashboard(request):
    if not request.user.is_authenticated:
        messages.error(request, "You Must Be Logged In To View This Page...")
        return redirect('home')
    
    user = request.user
    user_level = user.level
    
    # Get user's achievements
    user_achievements = UserAchievement.objects.filter(user=user).select_related('achievement')
    earned_achievements = [ua.achievement for ua in user_achievements]
    
    # Get all available achievements
    all_achievements = Achievement.objects.all()
    
    # Check for new achievements
    new_achievements, leveled_up = check_and_award_achievements(user)
    
    # Show messages for new achievements and level ups
    for achievement in new_achievements:
        messages.success(request, f"🏆 Achievement Unlocked: {achievement.name} (+{achievement.points_reward} XP)")
    
    if leveled_up:
        messages.success(request, f"🎉 Level Up! You're now Level {user_level.current_level}!")
    
    # Get leaderboard data
    leaderboard = UserLevel.objects.select_related('user').order_by('-current_level', '-experience_points')[:10]
    
    # Get user's recent activity for points
    recent_activities = UserActivity.objects.filter(user=user).order_by('-timestamp')[:10]
    
    # Calculate stats for achievements
    stats = {
        'posts': Meep.objects.filter(user=user).count(),
        'likes': user.meep_like.count(),  # Likes given by user
        'comments': Comment.objects.filter(user=user).count(),
        'followers': user.profile.followed_by.count(),
        'following': user.profile.follows.count(),
    }
    
    context = {
        'user_level': user_level,
        'earned_achievements': earned_achievements,
        'all_achievements': all_achievements,
        'leaderboard': leaderboard,
        'recent_activities': recent_activities,
        'stats': stats,
    }
    
    return render(request, 'gamification_dashboard.html', context)

def leaderboard(request):
    if not request.user.is_authenticated:
        messages.error(request, "You Must Be Logged In To View This Page...")
        return redirect('home')
    
    # Get different leaderboards
    level_leaderboard = UserLevel.objects.select_related('user').order_by('-current_level', '-experience_points')[:20]
    posts_leaderboard = User.objects.annotate(post_count=Count('meeps')).order_by('-post_count')[:20]
    engagement_leaderboard = User.objects.annotate(
        total_likes=Count('meep_like'),
        total_comments=Count('user_comments'),
        total_engagement=Count('meep_like') + Count('user_comments')
    ).order_by('-total_engagement')[:20]
    
    context = {
        'level_leaderboard': level_leaderboard,
        'posts_leaderboard': posts_leaderboard,
        'engagement_leaderboard': engagement_leaderboard,
    }
    
    return render(request, 'leaderboard.html', context)

# ===== UTILITY FUNCTIONS =====

def log_user_activity(user, activity_type, metadata=None):
    """Log user activity for analytics and gamification"""
    if metadata is None:
        metadata = {}
    
    UserActivity.objects.create(
        user=user,
        activity_type=activity_type,
        metadata=metadata
    )
    
    # Award points based on activity
    points_map = {
        'login': 1,
        'post': 10,
        'like': 2,
        'unlike': 1,
        'comment': 5,
        'comment_like': 1,
        'comment_unlike': 1,
        'reply': 3,
        'follow': 3,
        'unfollow': 1,
        'profile_update': 2,
        'search': 1,
        'share': 3,
    }
    
    points = points_map.get(activity_type, 0)
    if points > 0:
        user_level = user.level
        leveled_up = user_level.add_experience(points)
        user_level.save()
        
        # Note: We can't show messages here since we don't have access to request
        # Messages will be shown in the calling view functions

def check_and_award_achievements(user):
    """Check if user qualifies for new achievements"""
    stats = {
        'posts': Meep.objects.filter(user=user).count(),
        'likes': sum(meep.likes.count() for meep in Meep.objects.filter(likes=user)),
        'comments': Comment.objects.filter(user=user).count(),
        'followers': user.profile.followed_by.count(),
        'following': user.profile.follows.count(),
    }
    
    # Get all achievements user doesn't have
    earned_achievements = UserAchievement.objects.filter(user=user).values_list('achievement_id', flat=True)
    available_achievements = Achievement.objects.exclude(id__in=earned_achievements)
    
    new_achievements = []
    leveled_up = False
    
    for achievement in available_achievements:
        if achievement.achievement_type in stats:
            if stats[achievement.achievement_type] >= achievement.requirement_value:
                # Award achievement
                UserAchievement.objects.create(user=user, achievement=achievement)
                new_achievements.append(achievement)
                
                # Award points
                user_level = user.level
                if user_level.add_experience(achievement.points_reward):
                    leveled_up = True
                user_level.save()
    
    return new_achievements, leveled_up