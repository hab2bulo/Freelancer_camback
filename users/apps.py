
"""
=================================================================
                    users/apps.py
          Signal'larni ishga tushirish
=================================================================
"""

from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'
    
    def ready(self):
        """
        App ishga tushganda signal'larni import qiladi
        """
        import users.signals