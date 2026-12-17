package com.medibook.servlet;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
import com.medibook.model.AppointmentView;
import com.medibook.model.Doctor;
import com.medibook.model.Patient;
import com.medibook.model.Slot;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@WebServlet("/my-appointments")
public class MyAppointmentsServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer patientId = ServletHelper.getSessionPatientId(req);
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }

        String url = AppConfig.getPatientServiceUrl() + "/api/patients/" + patientId + "/appointments";
        ApiResponse apiResponse = apiClient.get(url);

        if (!apiResponse.isSuccess()) {
            ServletHelper.forwardError(req, resp, apiResponse, req.getContextPath() + "/doctors");
            return;
        }

        JsonObject root = apiResponse.getJsonObject();
        Patient patient = ApiClient.gson().fromJson(root, Patient.class);
        if (patient == null) {
            patient = new Patient();
            patient.setPatientId(patientId);
        }

        HttpSession session = req.getSession(false);
        if (session != null && patient.getName() != null && !patient.getName().isBlank()) {
            session.setAttribute("patient_name", patient.getName());
        }

        List<AppointmentView> appointments = new ArrayList<>();
        if (root != null && root.has("appointments") && root.get("appointments").isJsonArray()) {
            JsonArray arr = root.getAsJsonArray("appointments");
            for (JsonElement el : arr) {
                if (el.isJsonObject()) {
                    appointments.add(ApiClient.gson().fromJson(el, AppointmentView.class));
                }
            }
        }

        enrichAppointments(appointments);

        int threshold = AppConfig.LOYALTY_THRESHOLD;
        int completed = patient.getCompletedVisits();
        int visitsRemaining = Math.max(0, threshold - completed);
        int loyaltyProgressPercent = threshold > 0 ? Math.min(100, (completed * 100) / threshold) : 100;

        req.setAttribute("patient", patient);
        req.setAttribute("appointments", appointments);
        req.setAttribute("visitsRemaining", visitsRemaining);
        req.setAttribute("loyaltyProgressPercent", loyaltyProgressPercent);
        req.getRequestDispatcher("/my-appointments.jsp").forward(req, resp);
    }

    private void enrichAppointments(List<AppointmentView> appointments) {
        if (appointments.isEmpty()) {
            return;
        }

        Map<Integer, Doctor> doctors = new HashMap<>();
        ApiResponse docsResp = apiClient.get(AppConfig.getDoctorServiceUrl() + "/api/doctors");
        if (docsResp.isSuccess() && docsResp.getJson() != null && docsResp.getJson().isJsonArray()) {
            for (JsonElement el : docsResp.getJson().getAsJsonArray()) {
                Doctor d = ApiClient.gson().fromJson(el, Doctor.class);
                if (d != null) {
                    doctors.put(d.getDoctorId(), d);
                }
            }
        }

        Map<Integer, Slot> slotCache = new HashMap<>();
        for (AppointmentView appt : appointments) {
            Doctor doc = doctors.get(appt.getDoctorId());
            if (doc != null) {
                appt.setDoctorName(doc.getName());
                appt.setDoctorSpecialty(doc.getSpecialty());
                appt.setRoom(doc.getRoom());
            }

            if (appt.getSlotId() > 0 && (appt.getSlotDate() == null || appt.getStartTime() == null)) {
                Slot slot = slotCache.get(appt.getSlotId());
                if (slot == null) {
                    ApiResponse slotResp = apiClient.get(
                            AppConfig.getDoctorServiceUrl() + "/api/slots/" + appt.getSlotId());
                    if (slotResp.isSuccess() && slotResp.getJson() != null) {
                        slot = ApiClient.gson().fromJson(slotResp.getJson(), Slot.class);
                        if (slot != null) {
                            slotCache.put(appt.getSlotId(), slot);
                        }
                    }
                }
                if (slot != null) {
                    appt.setSlotDate(slot.getSlotDate());
                    appt.setStartTime(slot.getStartTime());
                }
            }

            if (appt.getAppointmentId() > 0 && appt.getInvoiceTotal() == null) {
                ApiResponse invResp = apiClient.get(
                        AppConfig.getBillingServiceUrl() + "/api/billing/invoices/" + appt.getAppointmentId());
                if (invResp.isSuccess() && invResp.getJsonObject() != null) {
                    JsonObject inv = invResp.getJsonObject();
                    if (inv.has("total") && !inv.get("total").isJsonNull()) {
                        appt.setInvoiceTotal(inv.get("total").getAsDouble());
                    }
                }
            }
        }
    }
}
