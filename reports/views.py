from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.generic import TemplateView
from django.http import HttpResponse
from datetime import date, timedelta
from core.permissions import CounselorOrAdminMixin
from .services import ReportService


class RiskReportView(CounselorOrAdminMixin, TemplateView):
    """
    Vista para generar reporte de estudiantes en riesgo.
    """

    template_name = 'reports/risk_report.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Obtener parámetros de filtro
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')

        # Convertir strings a fechas
        if start_date:
            start_date = date.fromisoformat(start_date)
        if end_date:
            end_date = date.fromisoformat(end_date)

        # Generar reporte
        report_data = ReportService.generate_risk_report(start_date, end_date)

        context['report_data'] = report_data
        context['start_date'] = start_date
        context['end_date'] = end_date

        return context


class RiskReportExportView(CounselorOrAdminMixin, TemplateView):
    """
    Vista para exportar reporte de riesgo a CSV.
    """

    def get(self, request, *args, **kwargs):
        # Obtener parámetros de filtro
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')

        # Convertir strings a fechas
        if start_date:
            start_date = date.fromisoformat(start_date)
        if end_date:
            end_date = date.fromisoformat(end_date)

        # Generar reporte
        report_data = ReportService.generate_risk_report(start_date, end_date)

        # Exportar a CSV
        return ReportService.export_to_csv(report_data, 'risk')



class TutoringReportView(CounselorOrAdminMixin, TemplateView):
    """
    Vista para generar reporte de sesiones de tutoría.
    """

    template_name = 'reports/tutoring_report.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Obtener parámetros de filtro
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')

        # Convertir strings a fechas
        if start_date:
            start_date = date.fromisoformat(start_date)
        if end_date:
            end_date = date.fromisoformat(end_date)

        # Generar reporte
        report_data = ReportService.generate_tutoring_report(start_date, end_date)

        context['report_data'] = report_data
        context['start_date'] = start_date
        context['end_date'] = end_date

        return context


class TutoringReportExportView(CounselorOrAdminMixin, TemplateView):
    """
    Vista para exportar reporte de tutorías a CSV.
    """

    def get(self, request, *args, **kwargs):
        # Obtener parámetros de filtro
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')

        # Convertir strings a fechas
        if start_date:
            start_date = date.fromisoformat(start_date)
        if end_date:
            end_date = date.fromisoformat(end_date)

        # Generar reporte
        report_data = ReportService.generate_tutoring_report(start_date, end_date)

        # Exportar a CSV
        return ReportService.export_to_csv(report_data, 'tutoring')
