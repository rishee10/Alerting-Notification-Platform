
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AlertViewSet, UserAlertViewSet, TeamViewSet

router = DefaultRouter()
router.register(r'alerts', AlertViewSet)
router.register(r'my-alerts', UserAlertViewSet, basename='useralert')
router.register(r'teams', TeamViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
]