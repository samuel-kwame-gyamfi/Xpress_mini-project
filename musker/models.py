from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.utils.html import escape
import re
from datetime import datetime, timedelta

# create meep model
class Meep(models.Model):
	user = models.ForeignKey(
		User, related_name="meeps", 
		on_delete=models.CASCADE
		)
	body = models.CharField(max_length=200)
	created_at = models.DateTimeField(auto_now_add=True)
	likes = models.ManyToManyField(User, related_name="meep_like", blank=True)

	# Keep track or count of likes
	def number_of_likes(self):
		return self.likes.count()
	
	# Count comments
	def number_of_comments(self):
		return self.comments.count()

	def linkified_body(self):
		text = escape(self.body)
		# Linkify @mentions
		text = re.sub(r'@([\w_]+)', r'<a href="/profile/\1/">@\1</a>', text)
		# Linkify #hashtags
		text = re.sub(r'#(\w+)', r'<a href="/hashtag/\1/">#\1</a>', text)
		return text

	def __str__(self):
		return(
			f"{self.user} "
			f"({self.created_at:%Y-%m-%d %H:%M}): "
			f"{self.body}..."
			)

# Comment model
class Comment(models.Model):
	meep = models.ForeignKey(Meep, related_name="comments", on_delete=models.CASCADE)
	user = models.ForeignKey(User, related_name="user_comments", on_delete=models.CASCADE)
	body = models.CharField(max_length=200)
	created_at = models.DateTimeField(auto_now_add=True)
	likes = models.ManyToManyField(User, related_name="comment_likes", blank=True)
	parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')

	def __str__(self):
		return(
			f"{self.user} commented on {self.meep.user}'s meep: "
			f"{self.body[:30]}..."
			)
	
	def number_of_likes(self):
		return self.likes.count()
	
	def number_of_replies(self):
		return self.replies.count()
	
	def is_reply(self):
		return self.parent is not None

# Create A User Profile Model
class Profile(models.Model):
	user = models.OneToOneField(User, on_delete=models.CASCADE)
	follows = models.ManyToManyField("self", 
		related_name="followed_by",
		symmetrical=False,
		blank=True)	
	
	date_modified = models.DateTimeField(auto_now=True)  # Fixed: removed User parameter
	profile_image = models.ImageField(null=True, blank=True, upload_to="images/")
	
	profile_bio = models.CharField(null=True, blank=True, max_length=500)
	homepage_link = models.CharField(null=True, blank=True, max_length=100)
	facebook_link = models.CharField(null=True, blank=True, max_length=100)
	instagram_link = models.CharField(null=True, blank=True, max_length=100) 
	linkedin_link = models.CharField(null=True, blank=True, max_length=100)
	
	def __str__(self):
		return self.user.username

# ===== GAMIFICATION SYSTEM =====

class UserLevel(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='level')
    current_level = models.IntegerField(default=1)
    experience_points = models.IntegerField(default=0)
    total_points_earned = models.IntegerField(default=0)
    last_activity = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - Level {self.current_level}"
    
    def add_experience(self, points):
        """Add experience points and check for level up"""
        self.experience_points += points
        self.total_points_earned += points
        self.last_activity = datetime.now()
        
        # Calculate new level (each level requires level * 100 points)
        new_level = 1
        temp_exp = self.experience_points
        while temp_exp >= new_level * 100:
            temp_exp -= new_level * 100
            new_level += 1
        
        if new_level > self.current_level:
            self.current_level = new_level
            return True  # Level up occurred
        return False
    
    def get_level_progress(self):
        """Get progress percentage to next level"""
        if self.current_level == 1:
            return min(100, (self.experience_points / 100) * 100)
        
        # Calculate points needed for current level
        points_for_current = sum(i * 100 for i in range(1, self.current_level))
        points_for_next = sum(i * 100 for i in range(1, self.current_level + 1))
        points_needed = points_for_next - points_for_current
        current_progress = self.experience_points - points_for_current
        
        return min(100, (current_progress / points_needed) * 100)

class Achievement(models.Model):
    ACHIEVEMENT_TYPES = [
        ('posts', 'Posts'),
        ('likes', 'Likes'),
        ('comments', 'Comments'),
        ('followers', 'Followers'),
        ('following', 'Following'),
        ('streak', 'Streak'),
        ('engagement', 'Engagement'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50, default='fas fa-trophy')  # FontAwesome icon
    achievement_type = models.CharField(max_length=20, choices=ACHIEVEMENT_TYPES)
    requirement_value = models.IntegerField()
    points_reward = models.IntegerField(default=10)
    rarity = models.CharField(max_length=20, choices=[
        ('common', 'Common'),
        ('rare', 'Rare'),
        ('epic', 'Epic'),
        ('legendary', 'Legendary'),
    ], default='common')
    
    def __str__(self):
        return f"{self.name} ({self.rarity})"

class UserAchievement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'achievement']
    
    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"

# ===== ANALYTICS SYSTEM =====

class UserActivity(models.Model):
    ACTIVITY_TYPES = [
        ('login', 'Login'),
        ('post', 'Post Created'),
        ('like', 'Post Liked'),
        ('unlike', 'Post Unliked'),
        ('comment', 'Comment Added'),
        ('comment_like', 'Comment Liked'),
        ('comment_unlike', 'Comment Unliked'),
        ('reply', 'Reply Added'),
        ('follow', 'User Followed'),
        ('unfollow', 'User Unfollowed'),
        ('profile_update', 'Profile Updated'),
        ('search', 'Search Performed'),
        ('share', 'Post Shared'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)  # Store additional data
    
    def __str__(self):
        return f"{self.user.username} - {self.activity_type} at {self.timestamp}"

class ContentAnalytics(models.Model):
    meep = models.OneToOneField(Meep, on_delete=models.CASCADE, related_name='analytics')
    views = models.IntegerField(default=0)
    unique_views = models.IntegerField(default=0)
    engagement_rate = models.FloatField(default=0.0)  # (likes + comments) / views
    avg_time_on_post = models.FloatField(default=0.0)  # in seconds
    shares = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Analytics for {self.meep.user.username}'s post"
    
    def update_engagement_rate(self):
        """Calculate and update engagement rate"""
        total_engagement = self.meep.likes.count() + self.meep.comments.count()
        if self.views > 0:
            self.engagement_rate = (total_engagement / self.views) * 100
        else:
            self.engagement_rate = 0
        self.save()

# Create Profile When New User Signs Up
def create_profile(sender, instance, created, **kwargs):
	if created:
		user_profile = Profile(user=instance)
		user_profile.save()
		# Have the user follow themselves - Fixed: use the created profile
		user_profile.follows.set([user_profile])
		user_profile.save()
		
		# Create user level for gamification
		UserLevel.objects.create(user=instance)

post_save.connect(create_profile, sender=User)