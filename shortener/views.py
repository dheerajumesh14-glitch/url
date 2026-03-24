from django.shortcuts import render, redirect
from .models import Url
from django.http import HttpResponse, JsonResponse, HttpResponseBadRequest
import json
import secrets
import string
from urllib.parse import urlparse
from django.db import transaction, models as djmodels
from django.utils import timezone

ALPHABET = string.ascii_letters + string.digits  # base62

def index(request):
    return render(request, 'index.html')


def is_valid_url(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme in ('http', 'https') and parsed.netloc != ''
    except Exception:
        return False


def generate_slug(length=6):
    # generate a random base62-like slug
    return ''.join(secrets.choice(ALPHABET) for _ in range(length))


def create(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('Only POST allowed')

    try:
        data = json.loads(request.body)
        url = data.get('url', '').strip()
    except Exception:
        return HttpResponseBadRequest('Invalid JSON')

    if not url:
        return HttpResponseBadRequest('URL is required')

    if not is_valid_url(url):
        return HttpResponseBadRequest('Invalid URL. Make sure it starts with http:// or https://')

    # ensure session exists
    if not request.session.session_key:
        request.session.create()
    s_key = request.session.session_key

    # generate unique slug (retry on collision)
    for _ in range(6):
        uid = generate_slug(6)
        if not Url.objects.filter(uuid=uid).exists():
            break
    else:
        # fallback to longer slug
        uid = generate_slug(8)

    new_url = Url(link=url, uuid=uid, creator_session=s_key)
    new_url.save()

    base = request.build_absolute_uri('/')[:-1]  # e.g. http://localhost:8000
    short = f"{base}/{uid}"

    return JsonResponse({
        'slug': uid,
        'short_url': short,
        'original_url': url,
        'hit_count': new_url.hit_count
    }, status=201)


def list_session(request):
    # returns all Urls created in this session
    if not request.session.session_key:
        request.session.create()
    s_key = request.session.session_key
    items = Url.objects.filter(creator_session=s_key).order_by('-created_at')
    data = [{
        'slug': it.uuid,
        'short_url': request.build_absolute_uri(f"/{it.uuid}"),
        'original_url': it.link,
        'hit_count': it.hit_count,
        'created_at': it.created_at.isoformat()
    } for it in items]
    return JsonResponse(data, safe=False)


def go(request, pk):
    # redirect and increment hit_count atomically
    try:
        url_details = Url.objects.get(uuid=pk)
    except Url.DoesNotExist:
        return HttpResponse('Not found', status=404)

    # atomic increment
    with transaction.atomic():
        Url.objects.filter(pk=url_details.pk).update(
            hit_count=djmodels.F('hit_count') + 1
        )
    # refresh object to get latest hit_count if needed
    url_details.refresh_from_db(fields=['hit_count'])
    return redirect(url_details.link)
