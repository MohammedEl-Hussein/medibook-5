package com.medibook.servlet;

import com.google.gson.JsonElement;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
import com.medibook.model.AppointmentView;
import com.medibook.model.Doctor;
import com.medibook.model.Slot;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@WebServlet("/reschedule")
public class RescheduleServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer appointmentId = ServletHelper.parsePositiveInt(req.getParameter("appointment_id"));
        if (appointmentId == null) {
            ServletHelper.forwardError(req, resp, 400, "VALIDATION_ERROR",
                    "Invalid appointment ID for rescheduling.",
                    req.getContextPath() + "/my-appointments");
            return;
        }

        ApiResponse apptResp = apiClient.get(
                AppConfig.getAppointmentServiceUrl() + "/api/appointments/" + appointmentId);
        if (!apptResp.isSuccess()) {
            ServletHelper.forwardError(req, resp, apptResp, req.getContextPath() + "/my-appointments");
            return;
        }

        AppointmentView appointment = ApiClient.gson().fromJson(apptResp.getJson(), AppointmentView.class);
        if (!"CONFIRMED".equalsIgnoreCase(appointment.getStatus())) {
            ServletHelper.forwardError(req, resp, 409, "INVALID_STATUS",
                    "Only CONFIRMED appointments can be rescheduled.",
                    req.getContextPath() + "/my-appointments");
            return;
        }

        int doctorId = appointment.getDoctorId();
        ApiResponse doctorResp = apiClient.get(AppConfig.getDoctorServiceUrl() + "/api/doctors/" + doctorId);
        if (!doctorResp.isSuccess()) {
            ServletHelper.forwardError(req, resp, doctorResp, req.getContextPath() + "/my-appointments");
            return;
        }
        Doctor doctor = ApiClient.gson().fromJson(doctorResp.getJson(), Doctor.class);

        if (appointment.getSlotId() > 0) {
            ApiResponse curSlotResp = apiClient.get(
                    AppConfig.getDoctorServiceUrl() + "/api/slots/" + appointment.getSlotId());
            if (curSlotResp.isSuccess() && curSlotResp.getJson() != null) {
                Slot curSlot = ApiClient.gson().fromJson(curSlotResp.getJson(), Slot.class);
                if (curSlot != null) {
                    appointment.setSlotDate(curSlot.getSlotDate());
                    appointment.setStartTime(curSlot.getStartTime());
                }
            }
        }

        ApiResponse slotsResp = apiClient.get(
                AppConfig.getDoctorServiceUrl() + "/api/doctors/" + doctorId + "/slots");
        if (!slotsResp.isSuccess()) {
            ServletHelper.forwardError(req, resp, slotsResp, req.getContextPath() + "/my-appointments");
            return;
        }

        Map<String, List<Slot>> slotsByDate = new LinkedHashMap<>();
        if (slotsResp.getJson() != null && slotsResp.getJson().isJsonArray()) {
            for (JsonElement el : slotsResp.getJson().getAsJsonArray()) {
                Slot slot = ApiClient.gson().fromJson(el, Slot.class);
                String key = slot.getSlotDate() != null ? slot.getSlotDate() : "Unknown Date";
                slotsByDate.computeIfAbsent(key, k -> new ArrayList<>()).add(slot);
            }
        }

        req.setAttribute("appointment", appointment);
        req.setAttribute("doctor", doctor);
        req.setAttribute("slotsByDate", slotsByDate);
        req.getRequestDispatcher("/reschedule.jsp").forward(req, resp);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer appointmentId = ServletHelper.parsePositiveInt(req.getParameter("appointment_id"));
        Integer newSlotId = ServletHelper.parsePositiveInt(req.getParameter("new_slot_id"));

        if (appointmentId == null || newSlotId == null) {
            ServletHelper.forwardError(req, resp, 400, "VALIDATION_ERROR",
                    "Please choose a valid new slot to reschedule your appointment.",
                    req.getContextPath() + "/my-appointments");
            return;
        }

        Map<String, Object> body = new LinkedHashMap<>();
        body.put("new_slot_id", newSlotId);

        String url = AppConfig.getAppointmentServiceUrl() + "/api/appointments/" + appointmentId + "/reschedule";
        ApiResponse apiResponse = apiClient.put(url, body);

        if (!apiResponse.isSuccess()) {
            ServletHelper.forwardError(req, resp, apiResponse,
                    req.getContextPath() + "/reschedule?appointment_id=" + appointmentId);
            return;
        }

        resp.sendRedirect(req.getContextPath() + "/my-appointments?rescheduled=1");
    }
}
