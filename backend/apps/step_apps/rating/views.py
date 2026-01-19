from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg
from ..orders.models import Task
from .models import Review
from .forms import ReviewForm

@login_required
def add_review(request, task_id):
    task = get_object_or_404(Task, pk=task_id)

    if request.user == task.customer:
        recipient = task.executor
    elif request.user == task.executor:
        recipient = task.customer
    else:
        messages.error(request, 'Вы не можете оставить отзыв по этому заданию')
        return redirect('orders:task_detail', pk=task_id)

    if not recipient:
        messages.error(request, 'Нельзя оставить отзыв - нет второго участника задания')
        return redirect('orders:task_detail', pk=task_id)

    if task.status != 'completed':
        messages.error(request, 'Можно оставлять отзывы только по завершенным заданиям')
        return redirect('orders:task_detail', pk=task_id)

    review = Review.objects.filter(reviewer=request.user, task=task).first()

    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review, task=task, user=request.user)
        if form.is_valid():
            review = form.save(commit=False)
            review.reviewer = request.user
            review.recipient = recipient
            review.task = task
            review.save()

            update_user_rating(recipient)

            messages.success(request, 'Отзыв успешно сохранен!')
            return redirect('accounts:profile', user_id=recipient.id)
    else:
        form = ReviewForm(instance=review, task=task, user=request.user)

    return render(request, 'rating/add_review.html', {
        'form': form,
        'task': task,
        'recipient': recipient,
        'is_edit': review is not None
    })

@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id)

    if request.user != review.reviewer:
        messages.error(request, 'Вы не можете удалить этот отзыв')
        return redirect('accounts:profile', user_id=review.recipient.id)

    recipient = review.recipient
    review.delete()

    update_user_rating(recipient)

    messages.success(request, 'Отзыв успешно удален!')
    return redirect('accounts:profile', user_id=recipient.id)

def update_user_rating(user):
    avg_rating = Review.objects.filter(recipient=user).aggregate(Avg('rating'))['rating__avg']
    user.rating = round(avg_rating, 1) if avg_rating else None
    user.save()