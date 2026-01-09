from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.core.models import SiteSettings

User = get_user_model()

class SiteSettingsTest(TestCase):
    def test_create_settings(self):
        """Test creating site settings"""
        settings = SiteSettings.get_instance()
        self.assertEqual(settings.site_name, "MYLMS")
        
        # Test singleton behavior
        settings2 = SiteSettings.get_instance()
        self.assertEqual(settings.id, settings2.id)