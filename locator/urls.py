from django.urls import path

from . import views

urlpatterns = [
    path("", views.atm_list, name="atm_list"),
    path("api/atms/", views.atm_api_list, name="atm_api_list"),
    path("api/atms/<int:atm_id>/", views.atm_api_detail, name="atm_api_detail"),
    path("atm/<int:atm_id>/", views.atm_detail, name="atm_detail"),
]
