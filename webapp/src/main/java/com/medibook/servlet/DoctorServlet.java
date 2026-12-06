package com.medibook.servlet;

import com.google.gson.JsonElement;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
import com.medibook.model.Doctor;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

@WebServlet("/doctors")
public class DoctorServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String specialty = req.getParameter("specialty");
        specialty = specialty == null ? "" : specialty.trim();

        String baseUrl = AppConfig.getDoctorServiceUrl() + "/api/doctors";
        String queryUrl = specialty.isEmpty()
                ? baseUrl
                : baseUrl + "?specialty=" + ApiClient.encode(specialty);

        ApiResponse doctorsResp = apiClient.get(queryUrl);
        if (!doctorsResp.isSuccess()) {
            req.setAttribute("errorMessage", doctorsResp.getErrorMessage());
            req.setAttribute("doctors", List.of());
            req.setAttribute("specialties", List.of());
            req.setAttribute("selectedSpecialty", specialty);
            req.getRequestDispatcher("/index.jsp").forward(req, resp);
            return;
        }

        List<Doctor> doctors = parseDoctors(doctorsResp.getJson());

        Set<String> specialties = new LinkedHashSet<>();
        List<Doctor> sourceForFilter = doctors;
        if (!specialty.isEmpty()) {
            ApiResponse allResp = apiClient.get(baseUrl);
            if (allResp.isSuccess()) {
                sourceForFilter = parseDoctors(allResp.getJson());
            }
        }
        for (Doctor d : sourceForFilter) {
            if (d.getSpecialty() != null && !d.getSpecialty().isBlank()) {
                specialties.add(d.getSpecialty());
            }
        }

        req.setAttribute("doctors", doctors);
        req.setAttribute("specialties", new ArrayList<>(specialties));
        req.setAttribute("selectedSpecialty", specialty);
        req.getRequestDispatcher("/index.jsp").forward(req, resp);
    }

    private List<Doctor> parseDoctors(JsonElement json) {
        List<Doctor> list = new ArrayList<>();
        if (json != null && json.isJsonArray()) {
            for (JsonElement item : json.getAsJsonArray()) {
                list.add(ApiClient.gson().fromJson(item, Doctor.class));
            }
        }
        return list;
    }
}
