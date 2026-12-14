package com.medibook.servlet;

import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
import com.medibook.model.BookingConfirmation;
import com.medibook.model.Doctor;
import com.medibook.model.Quote;
import com.medibook.model.Slot;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Confirms an appointment booking by calling Appointment Service
 * POST /api/appointments/book and forwards the response to confirmation.jsp.
 */
@WebServlet("/book")
public class BookServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer patientId = getSessionPatientId(req);
        Integer doctorId = parsePositiveInt(req.getParameter("doctor_id"));
        Integer slotId = parsePositiveInt(req.getParameter("slot_id"));
        String reason = req.getParameter("reason") == null ? "" : req.getParameter("reason").trim();

        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }
        if (doctorId == null || slotId == null) {
            req.setAttribute("errorMessage", "Missing doctor or slot selection. Please pick a time slot again.");
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
            return;
        }
        if (reason.isEmpty()) {
            req.setAttribute("errorMessage", "Please enter a reason for your visit.");
            reloadBookingContext(req, patientId, doctorId, slotId);
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
            return;
        }

        Map<String, Object> body = new LinkedHashMap<>();
        body.put("patient_id", patientId);
        body.put("doctor_id", doctorId);
        body.put("slot_id", slotId);
        body.put("reason", reason);

        ApiResponse bookResp = apiClient.post(
                AppConfig.getAppointmentServiceUrl() + "/api/appointments/book", body);

        if (!bookResp.isSuccess()) {
            req.setAttribute("errorMessage", bookResp.getErrorMessage());
            req.setAttribute("formReason", reason);
            reloadBookingContext(req, patientId, doctorId, slotId);
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
            return;
        }

        BookingConfirmation confirmation = ApiClient.gson().fromJson(
                bookResp.getJson(), BookingConfirmation.class);

        req.setAttribute("confirmation", confirmation);
        req.setAttribute("reason", reason);
        req.getRequestDispatcher("/confirmation.jsp").forward(req, resp);
    }

    private void reloadBookingContext(HttpServletRequest req, int patientId, int doctorId, int slotId) {
        ApiResponse doctorResp = apiClient.get(AppConfig.getDoctorServiceUrl() + "/api/doctors/" + doctorId);
        if (doctorResp.isSuccess() && doctorResp.getJson() != null) {
            req.setAttribute("doctor", ApiClient.gson().fromJson(doctorResp.getJson(), Doctor.class));
        }

        ApiResponse slotResp = apiClient.get(AppConfig.getDoctorServiceUrl() + "/api/slots/" + slotId);
        if (slotResp.isSuccess() && slotResp.getJson() != null) {
            Slot slot = ApiClient.gson().fromJson(slotResp.getJson(), Slot.class);
            if (slot != null && "AVAILABLE".equalsIgnoreCase(slot.getStatus())) {
                req.setAttribute("slot", slot);
            }
        }

        Map<String, Object> quoteBody = new LinkedHashMap<>();
        quoteBody.put("patient_id", patientId);
        quoteBody.put("doctor_id", doctorId);
        ApiResponse quoteResp = apiClient.post(
                AppConfig.getBillingServiceUrl() + "/api/billing/quote", quoteBody);
        if (quoteResp.isSuccess() && quoteResp.getJson() != null) {
            req.setAttribute("quote", ApiClient.gson().fromJson(quoteResp.getJson(), Quote.class));
        }
    }

    private Integer getSessionPatientId(HttpServletRequest req) {
        HttpSession session = req.getSession(false);
        if (session == null) {
            return null;
        }
        Object id = session.getAttribute("patient_id");
        if (id instanceof Number) {
            return ((Number) id).intValue();
        }
        return null;
    }

    private Integer parsePositiveInt(String raw) {
        if (raw == null || raw.isBlank()) {
            return null;
        }
        try {
            int val = Integer.parseInt(raw.trim());
            return val > 0 ? val : null;
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
