from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Q
from django.urls import reverse_lazy
from django.contrib.auth.models import User
from .models import Post, Friend, FriendRequest, Like, Comment
from .forms import PostForm, CommentForm


class Home(LoginRequiredMixin, ListView):
    model = Post
    template_name = 'social/home.html'
    context_object_name = 'posts'
    login_url = '/auth/login/'
    
    def get_queryset(self):
        # Get all friends of the current user
        friends = Friend.objects.filter(
            Q(person1=self.request.user) | Q(person2=self.request.user)
        )
        
        # Extract user IDs from friend relationships
        friend_ids = []
        for friend in friends:
            if friend.person1 == self.request.user:
                friend_ids.append(friend.person2.id)
            else:
                friend_ids.append(friend.person1.id)
        
        # Include the current user's ID
        friend_ids.append(self.request.user.id)
        
        # Return posts from friends and self
        return Post.objects.filter(user__id__in=friend_ids).order_by('-created_at')
    
    # Remove the form from context data since we're moving it to a separate page
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'social/post_create.html'  # Add this line
    success_url = reverse_lazy('home')
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Your post has been created!')
        return super().form_valid(form)


class PostDetailView(LoginRequiredMixin, DetailView):
    model = Post
    template_name = 'social/post_detail.html'
    context_object_name = 'post'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        return context


class FriendListView(LoginRequiredMixin, ListView):
    template_name = 'social/friend_list.html'
    context_object_name = 'friends'
    
    def get_queryset(self):
        # Get all friends of the current user
        friendships = Friend.objects.filter(
            Q(person1=self.request.user) | Q(person2=self.request.user)
        )
        
        # Extract the friend users (not the Friend objects)
        friends = []
        for friendship in friendships:
            if friendship.person1 == self.request.user:
                friends.append(friendship.person2)
            else:
                friends.append(friendship.person1)
        
        return friends
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['friends_count'] = len(context['friends'])
        return context


class UserListView(LoginRequiredMixin, ListView):
    model = User
    template_name = 'social/user_list.html'
    context_object_name = 'users'
    
    def get_queryset(self):
        # Exclude current user and existing friends/requests
        friends = Friend.objects.filter(
            Q(person1=self.request.user) | Q(person2=self.request.user)
        )
        friend_ids = set()
        for friend in friends:
            friend_ids.add(friend.person1.id)
            friend_ids.add(friend.person2.id)
        
        sent_requests = FriendRequest.objects.filter(from_user=self.request.user).values_list('to_user', flat=True)
        received_requests = FriendRequest.objects.filter(to_user=self.request.user).values_list('from_user', flat=True)
        
        # Get users who are not friends and don't have pending requests
        return User.objects.exclude(id=self.request.user.id).exclude(
            id__in=friend_ids
        ).exclude(
            id__in=sent_requests
        ).exclude(
            id__in=received_requests
        )


class UserSearchView(LoginRequiredMixin, ListView):
    template_name = 'social/user_search.html'
    context_object_name = 'users'
    paginate_by = 10
    
    def get_queryset(self):
        query = self.request.GET.get('q')
        if query:
            # Search for users by username, first name, or last name
            users = User.objects.filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query)
            ).exclude(id=self.request.user.id).order_by('username')
            
            # Annotate each user with friendship status
            for user in users:
                user.is_friend = Friend.objects.filter(
                    (Q(person1=self.request.user) & Q(person2=user)) | 
                    (Q(person1=user) & Q(person2=self.request.user))
                ).exists()
                
                user.has_pending_request = FriendRequest.objects.filter(
                    from_user=self.request.user, to_user=user, status='pending'
                ).exists()
            
            return users
        return User.objects.none().order_by('username')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context


def user_profile(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    # Check if they are already friends
    is_friend = Friend.objects.filter(
        (Q(person1=request.user) & Q(person2=user)) | 
        (Q(person1=user) & Q(person2=request.user))
    ).exists()
    
    has_pending_request = FriendRequest.objects.filter(
        from_user=request.user, to_user=user, status='pending'
    ).exists()
    
    # Get user's posts
    posts = Post.objects.filter(user=user).order_by('-created_at')
    
    context = {
        'profile_user': user,
        'is_friend': is_friend,
        'has_pending_request': has_pending_request,
        'posts': posts,
    }
    return render(request, 'social/user_profile.html', context)


def friend_requests(request):
    # Get pending requests sent to the current user
    received_requests = FriendRequest.objects.filter(
        to_user=request.user, 
        status='pending'
    )
    
    # Get pending requests sent by the current user
    sent_requests = FriendRequest.objects.filter(
        from_user=request.user,
        status='pending'
    )
    
    context = {
        'received_requests': received_requests,
        'sent_requests': sent_requests,
    }
    return render(request, 'social/friend_requests.html', context)


def send_friend_request(request, user_id):
    if request.method == 'POST':
        to_user = get_object_or_404(User, id=user_id)
        
        # Check if request already exists
        if FriendRequest.objects.filter(from_user=request.user, to_user=to_user).exists():
            messages.warning(request, 'Friend request already sent!')
            return redirect('user_profile', user_id=user_id)
        
        # Check if they are already friends
        if Friend.objects.filter(
            (Q(person1=request.user) & Q(person2=to_user)) | 
            (Q(person1=to_user) & Q(person2=request.user))
        ).exists():
            messages.warning(request, 'You are already friends!')
            return redirect('user_profile', user_id=user_id)
        
        # Create friend request
        FriendRequest.objects.create(
            from_user=request.user,
            to_user=to_user,
            status='pending'
        )
        
        messages.success(request, f'Friend request sent to {to_user.username}!')
        return redirect('user_profile', user_id=user_id)


def accept_friend_request(request, request_id):
    if request.method == 'POST':
        friend_request = get_object_or_404(
            FriendRequest, 
            id=request_id, 
            to_user=request.user,
            status='pending'
        )
        
        # Update request status
        friend_request.status = 'accepted'
        friend_request.save()
        
        # Create friend relationship (make sure person1 has lower ID to avoid duplicates)
        user1, user2 = sorted([friend_request.from_user, friend_request.to_user], key=lambda u: u.id)
        Friend.objects.create(person1=user1, person2=user2)
        
        messages.success(request, f'You are now friends with {friend_request.from_user.username}!')
        return redirect('friend_requests')


def reject_friend_request(request, request_id):
    if request.method == 'POST':
        friend_request = get_object_or_404(
            FriendRequest, 
            id=request_id, 
            to_user=request.user,
            status='pending'
        )
        friend_request.status = 'rejected'
        friend_request.save()
        
        messages.info(request, f'Friend request from {friend_request.from_user.username} rejected.')
        return redirect('friend_requests')


def cancel_friend_request(request, request_id):
    if request.method == 'POST':
        friend_request = get_object_or_404(
            FriendRequest, 
            id=request_id, 
            from_user=request.user,
            status='pending'
        )
        friend_request.delete()
        messages.info(request, 'Friend request cancelled.')
        return redirect('friend_requests')


def cancel_friend_request_by_user(request, user_id):
    if request.method == 'POST':
        to_user = get_object_or_404(User, id=user_id)
        friend_request = get_object_or_404(
            FriendRequest, 
            from_user=request.user,
            to_user=to_user,
            status='pending'
        )
        friend_request.delete()
        messages.info(request, f'Friend request to {to_user.username} cancelled.')
        return redirect('user_search')


def remove_friend(request, user_id):
    if request.method == 'POST':
        friend = get_object_or_404(User, id=user_id)
        
        # Find and delete the friendship
        friendship = Friend.objects.filter(
            (Q(person1=request.user) & Q(person2=friend)) | 
            (Q(person1=friend) & Q(person2=request.user))
        ).first()
        
        if friendship:
            friendship.delete()
            messages.info(request, f'{friend.username} has been removed from your friends.')
        
        return redirect('friend_list')


def like_post(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        
        if not created:
            # If like already exists, unlike the post
            like.delete()
            messages.info(request, 'Post unliked')
        else:
            messages.success(request, 'Post liked')
        
        return redirect('home')


def add_comment(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        form = CommentForm(request.POST)
        
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.post = post
            comment.save()
            messages.success(request, 'Comment added')
        
        return redirect('home')