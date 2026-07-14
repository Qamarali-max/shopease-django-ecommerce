from .models import Category


def categories_list(request):
    return {"nav_categories": Category.objects.filter(is_active=True)}
