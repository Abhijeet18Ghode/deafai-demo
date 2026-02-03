from django.core.management.base import BaseCommand
from signs.models import Sign
from django.core.files import File
from django.conf import settings
import os
import string


class Command(BaseCommand):
    help = 'Load all sign language data (ASL, ISL, and numbers)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing signs before loading new ones',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing signs...')
            Sign.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Cleared all existing signs'))

        media_root = settings.MEDIA_ROOT
        signs_path = os.path.join(media_root, 'signs')
        
        created_count = 0
        updated_count = 0
        
        # Load ASL letters (A-Z)
        asl_path = os.path.join(signs_path, 'ASL')
        if os.path.exists(asl_path):
            self.stdout.write('Loading ASL letters...')
            for letter in string.ascii_uppercase:
                image_filename = f'Sign_language_{letter}.png'
                image_path = os.path.join(asl_path, image_filename)
                
                if os.path.exists(image_path):
                    sign, created = Sign.objects.get_or_create(
                        word=letter,
                        sign_language='ASL',
                        sign_type='letter',
                        defaults={
                            'image': f'signs/ASL/{image_filename}'
                        }
                    )
                    if created:
                        created_count += 1
                        self.stdout.write(f'  Created ASL sign for: {letter}')
                    else:
                        # Update image path if needed
                        if not sign.image or sign.image.name != f'signs/ASL/{image_filename}':
                            sign.image = f'signs/ASL/{image_filename}'
                            sign.save()
                            updated_count += 1
                            self.stdout.write(f'  Updated ASL sign for: {letter}')
                else:
                    self.stdout.write(self.style.WARNING(f'  Image not found for ASL {letter}: {image_path}'))
        
        # Load ISL letters (A-Z)
        isl_path = os.path.join(signs_path, 'ISL')
        if os.path.exists(isl_path):
            self.stdout.write('Loading ISL letters...')
            for letter in string.ascii_uppercase:
                image_filename = f'{letter}.png'
                image_path = os.path.join(isl_path, image_filename)
                
                if os.path.exists(image_path):
                    sign, created = Sign.objects.get_or_create(
                        word=letter,
                        sign_language='ISL',
                        sign_type='letter',
                        defaults={
                            'image': f'signs/ISL/{image_filename}'
                        }
                    )
                    if created:
                        created_count += 1
                        self.stdout.write(f'  Created ISL sign for: {letter}')
                    else:
                        # Update image path if needed
                        if not sign.image or sign.image.name != f'signs/ISL/{image_filename}':
                            sign.image = f'signs/ISL/{image_filename}'
                            sign.save()
                            updated_count += 1
                            self.stdout.write(f'  Updated ISL sign for: {letter}')
                else:
                    self.stdout.write(self.style.WARNING(f'  Image not found for ISL {letter}: {image_path}'))
        
        # Load number signs (0-10)
        numbers_path = os.path.join(signs_path, 'No_Signs')
        if os.path.exists(numbers_path):
            self.stdout.write('Loading number signs...')
            for num in range(11):  # 0-10
                image_filename = f'Sign_language_{num}.png'
                image_path = os.path.join(numbers_path, image_filename)
                
                if os.path.exists(image_path):
                    sign, created = Sign.objects.get_or_create(
                        word=str(num),
                        sign_language='ASL',  # Numbers are ASL for now
                        sign_type='number',
                        defaults={
                            'image': f'signs/No_Signs/{image_filename}'
                        }
                    )
                    if created:
                        created_count += 1
                        self.stdout.write(f'  Created number sign for: {num}')
                    else:
                        # Update image path if needed
                        if not sign.image or sign.image.name != f'signs/No_Signs/{image_filename}':
                            sign.image = f'signs/No_Signs/{image_filename}'
                            sign.save()
                            updated_count += 1
                            self.stdout.write(f'  Updated number sign for: {num}')
                else:
                    self.stdout.write(self.style.WARNING(f'  Image not found for number {num}: {image_path}'))
        
        # Load space signs (if available)
        space_files = [
            ('signs/Sign_language_SPACE.svg.png', 'ASL'),
            ('signs/signs/Sign_language_SPACE.svg.png', 'ASL'),  # Alternative location
        ]
        
        self.stdout.write('Loading space signs...')
        for space_file, language in space_files:
            space_path = os.path.join(media_root, space_file)
            if os.path.exists(space_path):
                sign, created = Sign.objects.get_or_create(
                    word=' ',
                    sign_language=language,
                    sign_type='space',
                    defaults={
                        'image': space_file
                    }
                )
                if created:
                    created_count += 1
                    self.stdout.write(f'  Created {language} space sign')
                else:
                    if not sign.image or sign.image.name != space_file:
                        sign.image = space_file
                        sign.save()
                        updated_count += 1
                        self.stdout.write(f'  Updated {language} space sign')
                break  # Only need one space sign per language
        
        # Create ISL space sign if ASL exists (copy reference)
        asl_space = Sign.objects.filter(word=' ', sign_language='ASL', sign_type='space').first()
        if asl_space:
            isl_space, created = Sign.objects.get_or_create(
                word=' ',
                sign_language='ISL',
                sign_type='space',
                defaults={
                    'image': asl_space.image.name if asl_space.image else None
                }
            )
            if created:
                created_count += 1
                self.stdout.write('  Created ISL space sign (copied from ASL)')
        
        # Summary
        total_signs = Sign.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f'\nLoading complete!\n'
                f'Created: {created_count} new signs\n'
                f'Updated: {updated_count} existing signs\n'
                f'Total signs in database: {total_signs}'
            )
        )
        
        # Show breakdown by language and type
        self.stdout.write('\nBreakdown:')
        for language in ['ASL', 'ISL']:
            for sign_type in ['letter', 'number', 'space']:
                count = Sign.objects.filter(sign_language=language, sign_type=sign_type).count()
                if count > 0:
                    self.stdout.write(f'  {language} {sign_type}s: {count}')