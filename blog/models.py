from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings
from ckeditor.fields import RichTextField
from django.utils.text import slugify
from taggit.managers import TaggableManager
from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile

User = settings.AUTH_USER_MODEL

class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)

    class Meta:
        verbose_name_plural = "categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="posts")
    content = RichTextField()
    tags = TaggableManager(blank=True)
    featured_image = models.ImageField(upload_to="posts/%Y/%m/", blank=True, null=True)
    thumbnail = models.ImageField(upload_to="posts/thumbnails/%Y/%m/", blank=True, null=True, editable=False)
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    views = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        # slug generation
        if not self.slug:
            base = slugify(self.title)[:200]
            slug_candidate = base
            n = 1
            while Post.objects.filter(slug=slug_candidate).exists():
                slug_candidate = f"{base}-{n}"; n += 1
            self.slug = slug_candidate

        # thumbnail creation
        if self.featured_image and not self.thumbnail:
            try:
                img = Image.open(self.featured_image)
                img = img.convert("RGB")
                img.thumbnail((800, 600))
                thumb_io = BytesIO()
                img.save(thumb_io, format="JPEG", quality=85)
                thumb_name = f"thumb_{self.featured_image.name.split('/')[-1]}.jpg"
                self.thumbnail.save(thumb_name, ContentFile(thumb_io.getvalue()), save=False)
            except Exception:
                pass

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse("blog:post_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.title

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author_name = models.CharField(max_length=80)
    author_email = models.EmailField()
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=False)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment by {self.author_name} on {self.post}"
