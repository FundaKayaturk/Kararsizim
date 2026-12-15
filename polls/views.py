from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import PollForm
from .models import Poll

POLLS_PER_PAGE = 12


def get_page(request, polls):
    return Paginator(polls, POLLS_PER_PAGE).get_page(request.GET.get("sayfa"))


def poll_list(request):
    page = get_page(request, Poll.objects.for_display())
    return render(request, "polls/list.html", {"page": page})


@login_required
def my_polls(request):
    page = get_page(request, Poll.objects.for_display().filter(author=request.user))
    return render(request, "polls/mine.html", {"page": page})


def poll_detail(request, pk):
    poll = get_object_or_404(Poll.objects.for_display(), pk=pk)
    return render(request, "polls/detail.html", {"poll": poll})


@login_required
def poll_create(request):
    form = PollForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        poll = form.save(author=request.user)
        messages.success(request, "Anketin yayında!")
        return redirect(poll)
    return render(request, "polls/create.html", {"form": form})


@require_POST
def poll_delete(request, pk):
    poll = get_object_or_404(Poll.objects.visible(), pk=pk)
    if not request.user.is_authenticated:
        return redirect_to_login(poll.get_absolute_url())
    poll = get_object_or_404(Poll, pk=pk, author=request.user)
    poll.delete()
    messages.success(request, "Anketin silindi.")
    return redirect("polls:mine")
