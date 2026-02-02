from django.core.management.base import BaseCommand
from signs.models import Sign

class Command(BaseCommand):
    help = 'Update sign images to match SVG files'

    def handle(self, *args, **options):
        self.stdout.write("Updating sign images to match your SVG files...")
        
        # Update each letter sign
        letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        updated_count = 0
        
        for letter in letters:
            try:
                sign = Sign.objects.get(word=letter)
                # Update the image field to point to your SVG file
                sign.image = f'signs/Sign_language_{letter}.svg'
                sign.save()
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Updated {letter} -> Sign_language_{letter}.svg')
                )
                updated_count += 1
            except Sign.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'✗ Sign for letter {letter} not found in database')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'✗ Error updating {letter}: {e}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'\nUpdated {updated_count} sign images')
        )
        self.stdout.write("Your SVG files should now be displayed instead of placeholders!")