from .models import Category


def sections(request):
    return {"sections": Category.objects.filter(parent=None)}
