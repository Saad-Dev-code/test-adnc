import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'test_project.settings'
import django
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()
user, created = User.objects.get_or_create(username='test')
if created:
    user.set_password('1234')
    user.save()
    print('User "test" created.')
else:
    print('User "test" already exists.')
