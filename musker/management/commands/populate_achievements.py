from django.core.management.base import BaseCommand
from musker.models import Achievement

class Command(BaseCommand):
    help = 'Populate initial achievements for the gamification system'

    def handle(self, *args, **options):
        achievements_data = [
            # Posts achievements
            {
                'name': 'First Post',
                'description': 'Share your first thought with the world',
                'icon': 'fas fa-pen',
                'achievement_type': 'posts',
                'requirement_value': 1,
                'points_reward': 10,
                'rarity': 'common'
            },
            {
                'name': 'Regular Poster',
                'description': 'Share 10 posts with the community',
                'icon': 'fas fa-pen-fancy',
                'achievement_type': 'posts',
                'requirement_value': 10,
                'points_reward': 25,
                'rarity': 'common'
            },
            {
                'name': 'Content Creator',
                'description': 'Share 50 posts and become a content creator',
                'icon': 'fas fa-edit',
                'achievement_type': 'posts',
                'requirement_value': 50,
                'points_reward': 50,
                'rarity': 'rare'
            },
            {
                'name': 'Social Media Guru',
                'description': 'Share 100 posts and become a social media expert',
                'icon': 'fas fa-blog',
                'achievement_type': 'posts',
                'requirement_value': 100,
                'points_reward': 100,
                'rarity': 'epic'
            },
            
            # Likes achievements
            {
                'name': 'First Like',
                'description': 'Give your first like to show appreciation',
                'icon': 'fas fa-heart',
                'achievement_type': 'likes',
                'requirement_value': 1,
                'points_reward': 5,
                'rarity': 'common'
            },
            {
                'name': 'Supportive User',
                'description': 'Give 25 likes to support other users',
                'icon': 'fas fa-heart-broken',
                'achievement_type': 'likes',
                'requirement_value': 25,
                'points_reward': 20,
                'rarity': 'common'
            },
            {
                'name': 'Community Supporter',
                'description': 'Give 100 likes and become a community supporter',
                'icon': 'fas fa-heartbeat',
                'achievement_type': 'likes',
                'requirement_value': 100,
                'points_reward': 50,
                'rarity': 'rare'
            },
            
            # Comments achievements
            {
                'name': 'First Comment',
                'description': 'Leave your first comment to start a conversation',
                'icon': 'fas fa-comment',
                'achievement_type': 'comments',
                'requirement_value': 1,
                'points_reward': 10,
                'rarity': 'common'
            },
            {
                'name': 'Active Commenter',
                'description': 'Leave 25 comments and become an active participant',
                'icon': 'fas fa-comments',
                'achievement_type': 'comments',
                'requirement_value': 25,
                'points_reward': 30,
                'rarity': 'common'
            },
            {
                'name': 'Conversation Starter',
                'description': 'Leave 100 comments and become a conversation starter',
                'icon': 'fas fa-comment-dots',
                'achievement_type': 'comments',
                'requirement_value': 100,
                'points_reward': 75,
                'rarity': 'rare'
            },
            
            # Followers achievements
            {
                'name': 'First Follower',
                'description': 'Gain your first follower',
                'icon': 'fas fa-user-plus',
                'achievement_type': 'followers',
                'requirement_value': 1,
                'points_reward': 15,
                'rarity': 'common'
            },
            {
                'name': 'Growing Audience',
                'description': 'Gain 10 followers and build your audience',
                'icon': 'fas fa-users',
                'achievement_type': 'followers',
                'requirement_value': 10,
                'points_reward': 40,
                'rarity': 'common'
            },
            {
                'name': 'Influencer',
                'description': 'Gain 50 followers and become an influencer',
                'icon': 'fas fa-user-friends',
                'achievement_type': 'followers',
                'requirement_value': 50,
                'points_reward': 100,
                'rarity': 'rare'
            },
            {
                'name': 'Social Star',
                'description': 'Gain 100 followers and become a social media star',
                'icon': 'fas fa-star',
                'achievement_type': 'followers',
                'requirement_value': 100,
                'points_reward': 200,
                'rarity': 'epic'
            },
            {
                'name': 'Celebrity Status',
                'description': 'Gain 500 followers and achieve celebrity status',
                'icon': 'fas fa-crown',
                'achievement_type': 'followers',
                'requirement_value': 500,
                'points_reward': 500,
                'rarity': 'legendary'
            },
            
            # Following achievements
            {
                'name': 'First Follow',
                'description': 'Follow your first user',
                'icon': 'fas fa-user-plus',
                'achievement_type': 'following',
                'requirement_value': 1,
                'points_reward': 5,
                'rarity': 'common'
            },
            {
                'name': 'Network Builder',
                'description': 'Follow 25 users and build your network',
                'icon': 'fas fa-network-wired',
                'achievement_type': 'following',
                'requirement_value': 25,
                'points_reward': 30,
                'rarity': 'common'
            },
            {
                'name': 'Social Butterfly',
                'description': 'Follow 100 users and become a social butterfly',
                'icon': 'fas fa-butterfly',
                'achievement_type': 'following',
                'requirement_value': 100,
                'points_reward': 75,
                'rarity': 'rare'
            },
        ]
        
        created_count = 0
        for achievement_data in achievements_data:
            achievement, created = Achievement.objects.get_or_create(
                name=achievement_data['name'],
                defaults=achievement_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created achievement: {achievement.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Achievement already exists: {achievement.name}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} new achievements!')
        ) 