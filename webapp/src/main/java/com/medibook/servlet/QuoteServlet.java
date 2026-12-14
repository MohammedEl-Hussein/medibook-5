package com.medibook.servlet;

import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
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
 * Fetches doctor info, slot info, and live price breakdown via
 * Billing Service POST /api/billing/quote, then forwards to book.jsp.
 */
@WebServlet("/quote")
public class QuoteServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer patientId = getSessionPatientId(req);
        Integer doctorId = parsePositiveInt(req.getParameter("doctor_id"));
        Integer slotId = parsePositiveInt(req.getParameter("slot_id"));

        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }
        if (doctorId == null || slotId == null) {
            req.setAttribute("errorMessage", "Please select a valid doctor and time slot first.");
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
            return;
        }

        // 1. Load doctor info
        ApiResponse doctorResp = apiClient.get(AppConfig.getDoctorServiceUrl() + "/api/doctors/" + doctorId);
        if (!doctorResp.isSuccess()) {
            req.setAttribute("errorMessage", doctorResp.getErrorMessage());
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
            return;
        }
        Doctor doctor = ApiClient.gson().fromJson(doctorResp.getJson(), Doctor.class);

        // 2. Load slot info
        ApiResponse slotResp = apiClient.get(AppConfig.getDoctorServiceUrl() + "/api/slots/" + slotId);
        if (!slotResp.isSuccess()) {
            req.setAttribute("errorMessage", slotResp.getErrorMessage());
            req.setAttribute("doctor", doctor);
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
            return;
        }
        Slot slot = ApiClient.gson().fromJson(slotResp.getJson(), Slot.class);

        if (slot.getDoctorId() != doctorId) {
            req.setAttribute("errorMessage", "The selected slot does not belong to this doctor.");
            req.setAttribute("doctor", doctor);
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
            return;
        }
        if (slot.getStatus() != null && !"AVAILABLE".equalsIgnoreCase(slot.getStatus())) {
            req.setAttribute("errorMessage", "Slot " + slotId + " is already booked. Please choose another slot.");
            req.setAttribute("doctor", doctor);
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
            return;
        }

        // 3. Call Billing Service POST /api/billing/quote
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("patient_id", patientId);
        body.put("doctor_id", doctorId);

        ApiResponse quoteResp = apiClient.post(
                AppConfig.getBillingServiceUrl() + "/api/billing/quote", body);
        if (!quoteResp.isSuccess()) {
            req.setAttribute("errorMessage", quoteResp.getErrorMessage());
            req.setAttribute("doctor", doctor);
            req.setAttribute("slot", slot);
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
            return;
        }

        Quote quote = ApiClient.gson().fromJson(quoteResp.getJson(), Quote.class);

        req.setAttribute("doctor", doctor);
        req.setAttribute("slot", slot);
        req.setAttribute("quote", quote);
        req.getRequestDispatcher("/book.jsp").forward(req, resp);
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
