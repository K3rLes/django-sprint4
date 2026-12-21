from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post

POSTS_PER_PAGE = 10
require_form_methods = require_http_methods(['GET', 'HEAD', 'POST'])


def index(request):
    posts = Post.objects.filter(publication_conditions())
    page_obj = post_page(request, posts)
    return render(request, 'blog/index.html', {'page_obj': page_obj})


def post_detail(request, post_id):
    post = get_visible_post(request, post_id)
    return render_post_detail(request, post, CommentForm())


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True,
    )
    posts = category.posts.filter(publication_conditions())
    return render(
        request,
        'blog/category.html',
        {'category': category, 'page_obj': post_page(request, posts)},
    )


def publication_conditions():
    return Q(
        pub_date__lte=timezone.now(),
        is_published=True,
        category__is_published=True,
    )


def post_page(request, queryset):
    posts = (
        queryset.select_related('author', 'category', 'location')
        .annotate(comment_count=Count('comments'))
        .order_by('-pub_date', '-pk')
    )
    paginator = Paginator(posts, POSTS_PER_PAGE)
    return paginator.get_page(request.GET.get('page'))


def get_visible_post(request, post_id):
    conditions = publication_conditions()
    if request.user.is_authenticated:
        conditions |= Q(author=request.user)
    posts = Post.objects.select_related('author', 'category', 'location')
    return get_object_or_404(posts, conditions, pk=post_id)


def render_post_detail(request, post, form):
    return render(
        request,
        'blog/detail.html',
        {
            'post': post,
            'comments': post.comments.select_related('author'),
            'form': form,
        },
    )


def profile(request, username):
    owner = get_object_or_404(get_user_model(), username=username)
    posts = owner.posts.all()
    if request.user != owner:
        posts = posts.filter(publication_conditions())
    return render(
        request,
        'blog/profile.html',
        {'profile': owner, 'page_obj': post_page(request, posts)},
    )


@login_required
@require_form_methods
def edit_profile(request):
    data = request.POST if request.method == 'POST' else None
    form = ProfileForm(data, instance=request.user)
    if form.is_valid():
        owner = form.save()
        return redirect('blog:profile', username=owner.username)
    return render(request, 'blog/user.html', {'form': form})


@login_required
@require_form_methods
def post_form(request, post_id=None):
    if post_id is None:
        post = Post(author=request.user)
    else:
        post = get_object_or_404(Post, pk=post_id)
        if request.user.pk != post.author_id:
            return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
    else:
        form = PostForm(instance=post)
    if form.is_valid():
        form.save()
        if post_id is None:
            return redirect('blog:profile', username=request.user.username)
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
@require_form_methods
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user.pk != post.author_id:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(
        request, 'blog/create.html', {'form': PostForm(instance=post)},
    )


@login_required
@require_POST
def add_comment(request, post_id):
    post = get_visible_post(request, post_id)
    comment = Comment(post=post, author=request.user)
    form = CommentForm(request.POST, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render_post_detail(request, post, form)


@login_required
@require_form_methods
def edit_comment(request, post_id, comment_id):
    comment = get_own_comment(request, post_id, comment_id)
    data = request.POST if request.method == 'POST' else None
    form = CommentForm(data, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(
        request, 'blog/comment.html', {'comment': comment, 'form': form},
    )


@login_required
@require_form_methods
def delete_comment(request, post_id, comment_id):
    comment = get_own_comment(request, post_id, comment_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})


def get_own_comment(request, post_id, comment_id):
    return get_object_or_404(
        Comment, pk=comment_id, post_id=post_id, author=request.user,
    )
