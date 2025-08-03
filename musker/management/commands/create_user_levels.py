from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from musker.models import UserLevel

class Command(BaseCommand):
    help = 'Create UserLevel records for existing users'

    def handle(self, *args, **options):
        users_without_levels = User.objects.filter(level__isnull=True)
        
        if not users_without_levels.exists():
            self.stdout.write(
                self.style.SUCCESS('All users already have UserLevel records!')
            )
            return
        
        created_count = 0
        for user in users_without_levels:
            UserLevel.objects.create(user=user)
            created_count += 1
            self.stdout.write(f'Created UserLevel for user: {user.username}')
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} UserLevel records!')
        ) 