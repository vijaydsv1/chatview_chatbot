from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Setup admin user and create sample data for testing'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, default='admin', help='Admin username')
        parser.add_argument('--email', type=str, default='admin@example.com', help='Admin email')
        parser.add_argument('--password', type=str, default='admin123', help='Admin password')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']

        # Create superuser if doesn't exist
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_superuser(username, email, password)
            self.stdout.write(
                self.style.SUCCESS(f'Superuser "{username}" created successfully!')
            )
            
            # Create profile for admin
            UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'bio': 'System Administrator',
                    'is_online': True
                }
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Superuser "{username}" already exists!')
            )

        self.stdout.write(
            self.style.SUCCESS('Admin setup completed! You can now access /admin/')
        )