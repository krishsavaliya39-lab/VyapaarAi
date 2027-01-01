from desk import rag
from desk import suggest
from desk import flags
from desk import positive
from desk import replied
from desk import reply_score
from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from desk import accounts, panel, views

urlpatterns = [
    path("ai-draft/<int:pk>/", rag.ai_draft),
    path("suggest/<int:pk>/", suggest.suggest),
    path("flagreply/<int:pk>/", suggest.send),
    path("flagged/", flags.flagged),
    path("flag/<int:pk>/<str:state>/", flags.decide),
    path("report/<int:pk>/", flags.report),
    path("positive/", positive.positive),
    path("replies/", replied.replied),
    path("my-score/", reply_score.my_score),
    path("", views.new_ticket, name="new_ticket"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("ticket/<int:pk>/", views.ticket_detail, name="ticket"),
    path("login/", accounts.StaffLogin.as_view(), name="login"),
    path("admin-code/", accounts.admin_code, name="admin_code"),
    path("admin-login/", accounts.AdminLogin.as_view(), name="admin_login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("ticket/<int:pk>/reply/", views.send_reply, name="send_reply"),
    path("panel/", panel.panel, name="panel"),
    path("panel/staff/<int:pk>/", panel.toggle_staff, name="toggle_staff"),
    path("admin/", admin.site.urls),
]
from desk.profile import profile
urlpatterns.insert(0, path("profile/", profile, name="profile"))

from desk import stats
urlpatterns.insert(0, path("dashboard/", stats.dashboard, name="dashboard"))
urlpatterns.insert(0, path("track/", stats.track, name="track"))

from desk import stats
urlpatterns.insert(0, path("panel/account/<int:pk>/", stats.staff_view, name="staff_view"))

from desk.predict import predict
urlpatterns.insert(0, path("ticket/<int:pk>/predict/", predict, name="predict"))

from desk.intake import new_ticket as intake
urlpatterns.insert(0, path("", intake, name="new_ticket"))

from desk import delete
urlpatterns += [path("panel/delete/", delete.delete_tickets, name="delete_tickets")]

from desk import box
urlpatterns += [path("box-check/", box.box_check, name="box_check")]

from desk import reports
urlpatterns += [path("panel/csv/", reports.download_csv, name="download_csv"),
                path("panel/late/", reports.late_tickets, name="late_tickets")]
