from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404, redirect
from .models import Post, Category
from .forms import CommentForm, PostForm
from django.core.paginator import Paginator
from django.db.models import Q

def post_list(request, tag_slug=None, cat_slug=None):
    qs = Post.objects.filter(published=True)
    if cat_slug:
        qs = qs.filter(category__slug=cat_slug)
    q = request.GET.get('q')
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(content__icontains=q) | Q(tags__name__icontains=q)).distinct()
    paginator = Paginator(qs, 6)
    page = request.GET.get('page')
    posts = paginator.get_page(page)
    return render(request, "blog/post_list.html", {"posts": posts})

def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, published=True)
    post.views += 1
    post.save(update_fields=["views"])
    comments = post.comments.filter(approved=True)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.save()
            return redirect(post.get_absolute_url())
    else:
        form = CommentForm()
    return render(request, "blog/post_detail.html", {"post": post, "comments": comments, "form": form})
