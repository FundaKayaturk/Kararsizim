import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .forms import PollForm
from .models import Poll
from .voting import cast_vote, get_visitor_id, prepare_polls, set_visitor_cookie

POLLS_PER_PAGE = 12
ALREADY_VOTED = "Bu ankete zaten oy verdin."


def get_page(request, polls):
    page = Paginator(polls, POLLS_PER_PAGE).get_page(request.GET.get("sayfa"))
    page.object_list = prepare_polls(page.object_list, request.user, get_visitor_id(request))
    return page


def get_poll(pk, user, visitor_id):
    poll = get_object_or_404(Poll.objects.for_display(), pk=pk)
    return prepare_polls([poll], user, visitor_id)[0]


# Anket sayfaları kişiye göre değişir. never_cache, geri tuşuyla oy öncesi halin gelmesini önler.


@never_cache
def poll_list(request):
    page = get_page(request, Poll.objects.for_display())
    return render(request, "polls/list.html", {"page": page})


@never_cache
@login_required
def my_polls(request):
    page = get_page(request, Poll.objects.for_display().filter(author=request.user))
    return render(request, "polls/mine.html", {"page": page})


@never_cache
def poll_detail(request, pk):
    poll = get_poll(pk, request.user, get_visitor_id(request))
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
def poll_vote(request, pk):
    """vote.js isteğine kartın yeni HTML'ini, normal form isteğine yönlendirme döner."""
    is_fetch = request.headers.get("X-Requested-With") == "fetch"
    poll = get_object_or_404(Poll.objects.visible(), pk=pk)
    option = next((o for o in poll.options.all() if str(o.pk) == request.POST.get("option")), None)

    if option is None:
        if is_fetch:
            return HttpResponse(status=400)
        messages.error(request, "Bu seçenek bulunamadı, tekrar dene.")
        return redirect(get_vote_return_url(request, poll))

    known_visitor_id = get_visitor_id(request)
    visitor_id = known_visitor_id or uuid.uuid4()
    voted = cast_vote(poll, option, request.user, visitor_id)

    if is_fetch:
        context = {
            "poll": get_poll(pk, request.user, visitor_id),
            "notice": "" if voted else ALREADY_VOTED,
        }
        response = render(request, "polls/_poll_body.html", context)
    else:
        if not voted:
            messages.warning(request, ALREADY_VOTED)
        response = redirect(get_vote_return_url(request, poll))

    if voted and not known_visitor_id:
        set_visitor_cookie(response, visitor_id)
    return response


def get_vote_return_url(request, poll):
    """Oy verilen sayfaya, oylanan kartın hizasına döner."""
    url = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(
        url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        url = poll.get_absolute_url()
    return f"{url}#anket-{poll.pk}"


@require_POST
def poll_delete(request, pk):
    poll = get_object_or_404(Poll.objects.visible(), pk=pk)
    if not request.user.is_authenticated:
        return redirect_to_login(poll.get_absolute_url())
    poll = get_object_or_404(Poll, pk=pk, author=request.user)
    poll.delete()
    messages.success(request, "Anketin silindi.")
    return redirect("polls:mine")
