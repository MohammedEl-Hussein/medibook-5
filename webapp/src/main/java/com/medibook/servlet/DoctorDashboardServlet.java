package com.medibook.servlet;

import com.google.gson.JsonElement;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
import com.medibook.model.AppointmentView;
import com.medibook.model.Doctor;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

@WebServlet("/doctor")
public class DoctorDashboardServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        ApiResponse doctorsResp = apiClient.get(AppConfig.getDoctorServiceUrl() + "/api/doctors");
        if (!doctorsResp.isSuccess()) {
            ServletHelper.forwardError(req, resp, doctorsResp, req.getContextPath() + "/doctors");
            return;
        }

        List<Doctor> doctors = new ArrayList<>();
        if (doctorsResp.getJson() != null && doctorsResp.getJson().isJsonArray()) {
            for (JsonElement el : doctorsResp.getJson().getAsJsonArray()) {
                doctors.add(ApiClient.gson().fromJson(el, Doctor.class));
            }
        }

        Integer selectedDoctorId = ServletHelper.parsePositiveInt(req.getParameter("doctor_id"));
        String selectedDate = req.getParameter("date") == null ? "" : req.getParameter("date").trim();

        Doctor selectedDoctor = null;
        if (selectedDoctorId != null) {
            for (Doctor d : doctors) {
                if (d.getDoctorId() == selectedDoctorId) {
                    selectedDoctor = d;
                    break;
                }
            }
        }

        List<AppointmentView> appointments = new ArrayList<>();
        boolean searchExecuted = false;

        if (selectedDoctorId != null && !selectedDate.isEmpty()) {
            searchExecuted = true;
            String url = AppConfig.getAppointmentServiceUrl()
                    + "/api/appointments?doctor_id=" + selectedDoctorId
                    + "&date=" + ApiClient.encode(selectedDate);

            ApiResponse apptsResp = apiClient.get(url);
            if (!apptsResp.isSuccess()) {
                ServletHelper.forwardError(req, resp, apptsResp, req.getContextPath() + "/doctor");
                return;
            }

            if (apptsResp.getJson() != null && apptsResp.getJson().isJsonArray()) {
                for (JsonElement el : apptsResp.getJson().getAsJsonArray()) {
                    appointments.add(ApiClient.gson().fromJson(el, AppointmentView.class));
                }
            }
        }

        req.setAttribute("doctors", doctors);
        req.setAttribute("selectedDoctor", selectedDoctor);
        req.setAttribute("selectedDoctorId", selectedDoctorId);
        req.setAttribute("selectedDate", selectedDate);
        req.setAttribute("appointments", appointments);
        req.setAttribute("searchExecuted", searchExecuted);
        req.getRequestDispatcher("/doctor.jsp").forward(req, resp);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer appointmentId = ServletHelper.parsePositiveInt(req.getParameter("appointment_id"));
        Integer doctorId = ServletHelper.parsePositiveInt(req.getParameter("doctor_id"));
        String date = req.getParameter("date") == null ? "" : req.getParameter("date").trim();

        String backUrl = buildDashboardUrl(req.getContextPath(), doctorId, date, false);

        if (appointmentId == null) {
            ServletHelper.forwardError(req, resp, 400, "VALIDATION_ERROR",
                    "Invalid appointment ID provided for completion.", backUrl);
            return;
        }

        String url = AppConfig.getAppointmentServiceUrl() + "/api/appointments/" + appointmentId + "/complete";
        ApiResponse apiResponse = apiClient.put(url, null);

        if (!apiResponse.isSuccess()) {
            ServletHelper.forwardError(req, resp, apiResponse, backUrl);
            return;
        }

        resp.sendRedirect(buildDashboardUrl(req.getContextPath(), doctorId, date, true));
    }

    private String buildDashboardUrl(String contextPath, Integer doctorId, String date, boolean completed) {
        StringBuilder sb = new StringBuilder(contextPath).append("/doctor");
        boolean hasQuery = false;
        if (doctorId != null) {
            sb.append("?doctor_id=").append(doctorId);
            hasQuery = true;
        }
        if (date != null && !date.isEmpty()) {
            sb.append(hasQuery ? "&" : "?").append("date=").append(ApiClient.encode(date));
            hasQuery = true;
        }
        if (completed) {
            sb.append(hasQuery ? "&" : "?").append("completed=1");
        }
        return sb.toString();
    }
}
