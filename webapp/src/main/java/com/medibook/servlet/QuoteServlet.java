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

@WebServlet("/quote")
public class QuoteServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer patientId = ServletHelper.getSessionPatientId(req);
        Integer doctorId = ServletHelper.parsePositiveInt(req.getParameter("doctor_id"));
        Integer slotId = ServletHelper.parsePositiveInt(req.getParameter("slot_id"));

        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }
        if (doctorId == null || slotId == null) {
            ServletHelper.forwardError(req, resp, 400, "VALIDATION_ERROR",
                    "Please select a valid doctor and time slot first.",
                    req.getContextPath() + "/doctors");
            return;
        }

        ApiResponse doctorResp = apiClient.get(AppConfig.getDoctorServiceUrl() + "/api/doctors/" + doctorId);
        if (!doctorResp.isSuccess()) {
            ServletHelper.forwardError(req, resp, doctorResp, req.getContextPath() + "/doctors");
            return;
        }
        Doctor doctor = ApiClient.gson().fromJson(doctorResp.getJson(), Doctor.class);

        ApiResponse slotResp = apiClient.get(AppConfig.getDoctorServiceUrl() + "/api/slots/" + slotId);
        if (!slotResp.isSuccess()) {
            ServletHelper.forwardError(req, resp, slotResp,
                    req.getContextPath() + "/slots?doctor_id=" + doctorId);
            return;
        }
        Slot slot = ApiClient.gson().fromJson(slotResp.getJson(), Slot.class);

        if (slot.getDoctorId() != doctorId) {
            ServletHelper.forwardError(req, resp, 400, "VALIDATION_ERROR",
                    "The selected slot does not belong to this doctor.",
                    req.getContextPath() + "/slots?doctor_id=" + doctorId);
            return;
        }
        if (slot.getStatus() != null && !"AVAILABLE".equalsIgnoreCase(slot.getStatus())) {
            ServletHelper.forwardError(req, resp, 409, "SLOT_NOT_AVAILABLE",
                    "Slot " + slotId + " is already booked. Please choose another slot.",
                    req.getContextPath() + "/slots?doctor_id=" + doctorId);
            return;
        }

        Map<String, Object> body = new LinkedHashMap<>();
        body.put("patient_id", patientId);
        body.put("doctor_id", doctorId);

        ApiResponse quoteResp = apiClient.post(
                AppConfig.getBillingServiceUrl() + "/api/billing/quote", body);
        if (!quoteResp.isSuccess()) {
            ServletHelper.forwardError(req, resp, quoteResp,
                    req.getContextPath() + "/slots?doctor_id=" + doctorId);
            return;
        }

        Quote quote = ApiClient.gson().fromJson(quoteResp.getJson(), Quote.class);

        req.setAttribute("doctor", doctor);
        req.setAttribute("slot", slot);
        req.setAttribute("quote", quote);
        req.getRequestDispatcher("/book.jsp").forward(req, resp);
    }
}
