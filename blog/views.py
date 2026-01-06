from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
import blog.models as models
import blog.forms as forms


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {"form": form})


@login_required(login_url='login')
def home_page(request):
    posts_list = models.Post.objects.all().order_by('-created_at')
    query = request.GET.get('q')
    if query:
        posts_list = posts_list.filter(title__icontains=query)

    paginator = Paginator(posts_list, 5)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    return render(request, 'index.html', {'posts': posts})


def post_detail(request, pk):
    post = get_object_or_404(models.Post, pk=pk)
    session_key = f'viewed_post_{pk}'
    if not request.session.get(session_key, False):
        post.views_count += 1
        post.save()
        request.session[session_key] = True

    comments = post.comments.all()
    user_liked = False
    if request.user.is_authenticated:
        user_liked = models.Like.objects.filter(post=post, user=request.user).exists()

    context = {
        'post': post,
        'comments': comments,
        'user_liked': user_liked,
    }
    return render(request, 'post_detail.html', context)


@login_required
def create_post(request):
    if request.method == "POST":
        form = forms.PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('post_detail', pk=post.pk)
    else:
        form = forms.PostForm()
    return render(request, 'create_post.html', {'form': form})


@login_required
def post_edit(request, pk):
    post = get_object_or_404(models.Post, pk=pk)
    if post.author != request.user:
        raise PermissionDenied

    if request.method == "POST":
        form = forms.PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            post = form.save()
            return redirect('post_detail', pk=post.pk)
    else:
        form = forms.PostForm(instance=post)
    return render(request, 'create_post.html', {'form': form, 'edit': True})


@login_required
def post_delete(request, pk):
    post = get_object_or_404(models.Post, pk=pk)
    if post.author != request.user:
        raise PermissionDenied

    if request.method == "POST":
        post.delete()
        return redirect('index')
    return render(request, 'post_confirm_delete.html', {'post': post})


@login_required
def add_comment(request, pk):
    post = get_object_or_404(models.Post, pk=pk)
    if request.method == 'POST':
        text = request.POST.get('text')
        if text:
            models.Comment.objects.create(
                post=post,
                user=request.user,
                text=text
            )
    return redirect('post_detail', pk=post.pk)


@login_required
def like_post(request, pk):
    post = get_object_or_404(models.Post, pk=pk)
    like_qs = models.Like.objects.filter(post=post, user=request.user)
    if like_qs.exists():
        like_qs.delete()
    else:
        models.Like.objects.create(post=post, user=request.user)
    return redirect('post_detail', pk=post.pk)


def profile_view(request, username):
    user_profile = get_object_or_404(User, username=username)
    user_posts = models.Post.objects.filter(author=user_profile).order_by('-created_at')
    total_likes = models.Like.objects.filter(post__author=user_profile).count()
    return render(request, 'profile.html', {
        'user_profile': user_profile,
        'user_posts': user_posts,
        'total_likes': total_likes
    })