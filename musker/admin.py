from django.contrib import admin
from django.contrib.auth.models import Group, User
from .models import Profile, Meep, Comment, UserLevel, Achievement, UserAchievement, UserActivity, ContentAnalytics

# Unregister Groups
admin.site.unregister(Group)

# Mix Profile info into User info
class ProfileInline(admin.StackedInline):
	model = Profile

# Extend User Model
class UserAdmin(admin.ModelAdmin):
	model = User
	# Just display username fields on admin page
	fields = ["username"]
	inlines = [ProfileInline]

# Unregister initial User
admin.site.unregister(User)

# Reregister User and Profile
admin.site.register(User, UserAdmin)
# No need to register Profile separately as it's included as an inline with User

# Register Meeps
admin.site.register(Meep)

# Register Comments
admin.site.register(Comment)

# Gamification Models
@admin.register(UserLevel)
class UserLevelAdmin(admin.ModelAdmin):
    list_display = ['user', 'current_level', 'experience_points', 'total_points_earned', 'last_activity']
    list_filter = ['current_level', 'last_activity']
    search_fields = ['user__username', 'user__email']
    ordering = ['-current_level', '-experience_points']

@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['name', 'achievement_type', 'requirement_value', 'points_reward', 'rarity']
    list_filter = ['achievement_type', 'rarity']
    search_fields = ['name', 'description']
    ordering = ['achievement_type', 'requirement_value']

@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ['user', 'achievement', 'earned_at']
    list_filter = ['achievement__rarity', 'earned_at']
    search_fields = ['user__username', 'achievement__name']
    ordering = ['-earned_at']

# Analytics Models
@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['user', 'activity_type', 'timestamp']
    list_filter = ['activity_type', 'timestamp']
    search_fields = ['user__username']
    ordering = ['-timestamp']
    readonly_fields = ['timestamp']

@admin.register(ContentAnalytics)
class ContentAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['meep', 'views', 'unique_views', 'engagement_rate', 'shares', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['meep__user__username', 'meep__body']
    ordering = ['-updated_at']
    readonly_fields = ['created_at', 'updated_at']