from django.urls import path
from . import views

app_name = "blog"

urlpatterns = [
    path("", views.post_list, name="post_list"),
    path("category/<slug:cat_slug>/", views.post_list, name="post_list_by_category"),
    path("post/<slug:slug>/", views.post_detail, name="post_detail"),
]
