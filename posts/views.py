def homepage(request):
    from .models import Post, Category
    posts = Post.objects.order_by('-timestamp')[:6]
    categories = Category.objects.all()
    context = {
        'object_list': posts,
        'categories': categories,
    }
    return render(request, 'homepage.html', context)
from django.shortcuts import render
from django.db.models import Q 
from .models import Category, Post, Author, Tag

def get_author(user):
    qs = Author.objects.filter(user=user)
    if qs.exists():
        return qs[0]
    return None


# Correct post detail view with view count increment
def post(request, slug):
    post = Post.objects.get(slug=slug)
    # Increment view count
    post.view_count += 1
    post.save(update_fields=["view_count"])
    latest = Post.objects.order_by('-timestamp')[:3]
    comments = post.comments.all().order_by('-created_at')
    user_like = None
    like_count = post.likes.count()
    user_fav = None
    fav_count = post.favourites.count()
    if request.user.is_authenticated:
        user_like = post.likes.filter(user=request.user).first()
        user_fav = post.favourites.filter(user=request.user).first()

    # Handle new comment, like/unlike, or favourite/unfavourite submission
    if request.method == 'POST' and request.user.is_authenticated:
        if 'content' in request.POST:
            content = request.POST.get('content')
            if content:
                from .models import Comment
                Comment.objects.create(post=post, user=request.user, content=content)
        elif 'like' in request.POST:
            from .models import Like
            if user_like:
                user_like.delete()  # Unlike
            else:
                Like.objects.create(post=post, user=request.user)  # Like
            return render(request, 'post.html', {
                'post': post,
                'latest': latest,
                'comments': comments,
                'user_like': post.likes.filter(user=request.user).first(),
                'like_count': post.likes.count(),
                'user_fav': post.favourites.filter(user=request.user).first(),
                'fav_count': post.favourites.count(),
            })
        elif 'favourite' in request.POST:
            from .models import Favourite
            if user_fav:
                user_fav.delete()  # Unfavourite
            else:
                Favourite.objects.create(post=post, user=request.user)  # Favourite
            return render(request, 'post.html', {
                'post': post,
                'latest': latest,
                'comments': comments,
                'user_like': post.likes.filter(user=request.user).first(),
                'like_count': post.likes.count(),
                'user_fav': post.favourites.filter(user=request.user).first(),
                'fav_count': post.favourites.count(),
            })

    context = {
        'post': post,
        'latest': latest,
        'comments': comments,
        'user_like': user_like,
        'like_count': like_count,
        'user_fav': user_fav,
        'fav_count': fav_count,
    }
    return render(request, 'post.html', context)

def about (request):
    from .models import About
    about_obj = About.objects.first()
    return render(request, 'about_page.html', {'about': about_obj})

def search(request):
    queryset = Post.objects.all()
    query = request.GET.get('q')
    if query:
        queryset = queryset.filter(
            Q(title__icontains=query) |
            Q(overview__icontains=query)
        ).distinct()
    context = {
        'object_list': queryset
    }
    return render(request, 'search_bar.html', context)


def postlist (request,slug):
    category = Category.objects.get(slug = slug)
    posts = Post.objects.filter(categories__in=[category])

    context = {
        'posts': posts,
        'category': category,
    }
    return render(request, 'post_list.html', context)

def allposts(request):
    posts = Post.objects.order_by('-timestamp')

    context = {
        'posts': posts,
    }
    return render(request, 'all_posts.html', context)

def tag_list(request):
    tags = Tag.objects.all()
    return render(request, 'tags_list.html', {'tags': tags})