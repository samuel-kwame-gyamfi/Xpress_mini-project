from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from musker.models import UserActivity, UserLevel
from datetime import datetime, timedelta
import random

class Command(BaseCommand):
    help = 'Add test activity for existing users'

    def handle(self, *args, **options):
        users = User.objects.all()
        
        if not users.exists():
            self.stdout.write(
                self.style.WARNING('No users found!')
            )
            return
        
        activity_types = ['login', 'post', 'like', 'comment', 'follow', 'search']
        
        created_count = 0
        for user in users:
            # Add some random activity for each user
            for i in range(random.randint(5, 15)):
                activity_type = random.choice(activity_types)
                # Create activity with timestamp in the past
                timestamp = datetime.now() - timedelta(days=random.randint(1, 30))
                
                activity = UserActivity.objects.create(
                    user=user,
                    activity_type=activity_type,
                    timestamp=timestamp
                )
                created_count += 1
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} test activity records!')
        ) 