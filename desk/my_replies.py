from .models import Activity


def my_replies(request):
    if request.GET.get("status") != "resolved" or not request.user.is_authenticated:
        return {}
    logs = Activity.objects.filter(user=request.user, action="Reply")
    return {"my_replies": logs.select_related("ticket").order_by("-at")}
