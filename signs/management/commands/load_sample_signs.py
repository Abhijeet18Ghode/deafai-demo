from django.core.management.base import BaseCommand
from signs.models import Sign
from django.core.files.base import ContentFile
import string


class Command(BaseCommand):
    help = 'Load A-Z letter signs for fingerspelling'

    def handle(self, *args, **options):
        # Create signs for all letters A-Z
        letters = string.ascii_uppercase
        
        created_count = 0
        for letter in letters:
            sign, created = Sign.objects.get_or_create(
                word=letter,
                defaults={
                    'image': None  # We'll use placeholder for now
                }
            )
            if created:
                created_count += 1
                self.stdout.write(f'Created sign for letter: {letter}')
            else:
                self.stdout.write(f'Sign already exists for letter: {letter}')
        
        # Also add space character for word separation
        space_sign, created = Sign.objects.get_or_create(
            word=' ',
            defaults={
                'image': None
            }
        )
        if created:
            created_count += 1
            self.stdout.write('Created sign for: SPACE')
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully loaded {created_count} new letter signs')
        )