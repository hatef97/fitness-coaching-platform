import os

from django.urls import include, path, re_path
from apps.public_auth.api import csrf_bootstrap
from apps.admin_security.views import administration_unavailable
from apps.public_auth.api import RegistrationRequestView, LoginRequestView
from apps.public_auth.api import RegistrationVerifyView, LoginVerifyView, RefreshView, LogoutView, OwnAccountView, DashboardView
from apps.accounts.api import OwnProfileView
from apps.assessments.api import AssessmentDraftView,AssessmentShareView,SensitiveConsentWithdrawalView,AssessmentDeleteView,AssessmentDeletionStatusView,AssessmentFieldDeleteView
from apps.assessments.file_api import AttachmentListView,AttachmentDeleteView,AttachmentStatusView,AttachmentGrantView,AttachmentContentView
from apps.coaching.api import (CoachListView, CoachDetailView, OwnProfessionalProfileView,
    PublicPackageListView, OwnedPackageListView, OwnedPackageDetailView, OwnCapacityView)
from apps.engagements.api import (AthleteEngagementListView, CoachEngagementListView, EngagementDetailView,
    AssessmentView, AcceptEngagementView, CloseEngagementView, WithdrawEngagementView, EngagementFinancialView, EngagementInvoiceView,
    InitialConsentWithdrawalView)
from django.conf import settings
from apps.finance.api import (PaymentAttemptCreateView,MockOutcomeView,PaymentAttemptDetailView,PaymentAttemptVerifyView,
    EngagementFinancialHistoryView,EngagementRefundHistoryView)
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('api/v1/assessment-files/<uuid:file_id>/',AttachmentDeleteView.as_view(),name='assessment-file-delete'),
    path('api/v1/assessment-files/<uuid:file_id>/status/',AttachmentStatusView.as_view(),name='assessment-file-status'),
    path('api/v1/assessment-files/<uuid:file_id>/access-grant/',AttachmentGrantView.as_view(),name='assessment-file-grant'),
    path('api/v1/assessment-files/<uuid:file_id>/content/',AttachmentContentView.as_view(),name='assessment-file-content'),
    path('api/v1/engagements/<uuid:engagement_id>/assessment-files/',AttachmentListView.as_view(),name='assessment-files'),
    path('api/v1/engagements/<uuid:engagement_id>/assessment/<str:kind>/draft/',AssessmentDraftView.as_view(),name='assessment-draft'),
    path('api/v1/engagements/<uuid:engagement_id>/assessment/<str:kind>/share/',AssessmentShareView.as_view(),name='assessment-share'),
    path('api/v1/engagements/<uuid:engagement_id>/assessment/SENSITIVE/withdraw-consent/',SensitiveConsentWithdrawalView.as_view(),name='sensitive-consent-withdrawal'),
    path('api/v1/engagements/<uuid:engagement_id>/financial-history/',EngagementFinancialHistoryView.as_view(),name='engagement-financial-history'),
    path('api/v1/engagements/<uuid:engagement_id>/refunds/',EngagementRefundHistoryView.as_view(),name='engagement-refund-history'),
    path('api/v1/engagements/<uuid:engagement_id>/payment-attempts/',PaymentAttemptCreateView.as_view(),name='payment-attempt-create'),
    path('api/v1/payment-attempts/<uuid:attempt_id>/mock-outcome/',MockOutcomeView.as_view(),name='payment-mock-outcome'),
    path('api/v1/payment-attempts/<uuid:attempt_id>/',PaymentAttemptDetailView.as_view(),name='payment-attempt-detail'),
    path('api/v1/payment-attempts/<uuid:attempt_id>/verify/',PaymentAttemptVerifyView.as_view(),name='payment-attempt-verify'),
    path('api/v1/athlete/engagements/',AthleteEngagementListView.as_view(),name='athlete-engagements'),
    path('api/v1/coach/engagements/',CoachEngagementListView.as_view(),name='coach-engagements'),
    path('api/v1/engagements/<uuid:engagement_id>/',EngagementDetailView.as_view(),name='engagement-detail'),
    path('api/v1/engagements/<uuid:engagement_id>/assessment/',AssessmentView.as_view(),name='engagement-assessment'),
    path('api/v1/engagements/<uuid:engagement_id>/assessment/<str:kind>/',AssessmentDeleteView.as_view(),name='assessment-delete'),
    path('api/v1/engagements/<uuid:engagement_id>/assessment/<str:kind>/fields/<str:field>/',AssessmentFieldDeleteView.as_view(),name='assessment-field-delete'),
    path('api/v1/engagements/<uuid:engagement_id>/deletion-status/',AssessmentDeletionStatusView.as_view(),name='assessment-deletion-status'),
    path('api/v1/engagements/<uuid:engagement_id>/assessment/INITIAL/withdraw-consent/',InitialConsentWithdrawalView.as_view(),name='initial-consent-withdrawal'),
    path('api/v1/engagements/<uuid:engagement_id>/accept/',AcceptEngagementView.as_view(),name='engagement-accept'),
    path('api/v1/engagements/<uuid:engagement_id>/reject/',CloseEngagementView.as_view(action='reject'),name='engagement-reject'),
    path('api/v1/engagements/<uuid:engagement_id>/withdraw/',WithdrawEngagementView.as_view(),name='engagement-withdraw'),
    path('api/v1/engagements/<uuid:engagement_id>/cancel/',CloseEngagementView.as_view(action='cancel'),name='engagement-cancel'),
    path('api/v1/engagements/<uuid:engagement_id>/invoice/',EngagementInvoiceView.as_view(),name='engagement-invoice'),
    path('api/v1/engagements/<uuid:engagement_id>/financial-summary/',EngagementFinancialView.as_view(),name='engagement-financial-summary'),
    path("api/v1/coaches/", CoachListView.as_view(), name="coach-list"),
    path("api/v1/coaches/<uuid:coach_id>/", CoachDetailView.as_view(), name="coach-detail"),
    path("api/v1/coach/professional-profile/", OwnProfessionalProfileView.as_view(), name="own-professional-profile"),
    path("api/v1/coaches/<uuid:coach_id>/packages/", PublicPackageListView.as_view(), name="coach-public-packages"),
    path("api/v1/coach/packages/", OwnedPackageListView.as_view(), name="own-packages"),
    path("api/v1/coach/packages/<uuid:package_id>/", OwnedPackageDetailView.as_view(), name="own-package-detail"),
    path("api/v1/coach/capacity/", OwnCapacityView.as_view(), name="own-capacity"),
    path("api/v1/auth/csrf/", csrf_bootstrap, name="csrf-bootstrap"),
    path("api/v1/auth/registration/request/", RegistrationRequestView.as_view(), name="registration-request"),
    path("api/v1/auth/login/request/", LoginRequestView.as_view(), name="login-request"),
    path("api/v1/auth/session/registration/verify/", RegistrationVerifyView.as_view(), name="registration-verify"),
    path("api/v1/auth/session/login/verify/", LoginVerifyView.as_view(), name="login-verify"),
    path("api/v1/auth/session/refresh/", RefreshView.as_view(), name="session-refresh"),
    path("api/v1/auth/session/logout/", LogoutView.as_view(), name="session-logout"),
    path("api/v1/me/", OwnAccountView.as_view(), name="own-account"),
    path("api/v1/me/profile/", OwnProfileView.as_view(), name="own-profile"),
    path("api/v1/dashboards/athlete/", DashboardView.as_view(role="ATHLETE"), name="athlete-dashboard"),
    path("api/v1/dashboards/coach/", DashboardView.as_view(role="COACH"), name="coach-dashboard"),
]

if settings.FCP_ADMIN_LOGIN_ENABLED:
    urlpatterns += [path("", include("apps.admin_security.urls"))]
else:
    urlpatterns += [re_path(r"^admin(?:/.*)?$", administration_unavailable, name="administration-unavailable")]

# Wrapper settings (administration/migration/operations) retain deployed privacy.
if os.environ.get("FCP_ENVIRONMENT") != "production":
    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(authentication_classes=[], permission_classes=[]), name="schema"),
        path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema", authentication_classes=[], permission_classes=[]), name="swagger-ui"),
    ]
