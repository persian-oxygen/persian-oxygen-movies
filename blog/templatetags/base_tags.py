from django import template
from ..models import Article, Category
from django.db.models import Count, Q
from datetime import datetime, timedelta
from django.contrib.contenttypes.models import ContentType
from django.utils.safestring import mark_safe


register = template.Library()

@register.simple_tag
def title():
    #return "Persian Oxygen"
	return mark_safe(
        '<span class="brand-persian">Persian</span>'
        '<span class="brand-oxygen"> Oxygen</span>'
    )


@register.inclusion_tag("blog/partials/category_navbar.html")
def category_navbar():
	return {
		"category": Category.objects.filter(status=True)
	}


@register.inclusion_tag("blog/partials/sidebar.html")
def popular_articles():
	last_month = datetime.today() - timedelta(days=30)
	return {
		"articles": Article.objects.published().annotate(
			count=Count('hits', filter=Q(articlehit__created__gt=last_month))
		).order_by('-count', '-publish')[:5],
		"title": "Most Viewed Articles of the Month"
	}


@register.inclusion_tag("blog/partials/sidebar.html")
def hot_articles():
	last_month = datetime.today() - timedelta(days=30)
	content_type_id = ContentType.objects.get(app_label='blog', model='article').id
	return {
		"articles": Article.objects.published().annotate(
			count=Count('comments', filter=Q(comments__posted__gt=last_month) & Q(comments__content_type_id=content_type_id))
		).order_by('-count', '-publish')[:5],
		"title": "Hot Articles of the Month"
	}


@register.inclusion_tag("registration/partials/link.html", takes_context=False)
def link(request, link_name, content, classes):
    url_names = {
        "home": "account:dashboard",
    }

    return {
        "request": request,
        "link_name": link_name,
        "link": url_names.get(link_name, "account:{}".format(link_name)),
        "content": content,
        "classes": classes,
    }
