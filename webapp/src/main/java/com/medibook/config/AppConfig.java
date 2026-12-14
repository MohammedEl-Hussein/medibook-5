package com.medibook.config;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

/**
 * Single configuration class for MediBook-5.
 * Loads team number T and microservice URLs from config.properties.
 */
public final class AppConfig {

    private static final Properties PROPS = new Properties();

    static {
        try (InputStream in = AppConfig.class.getClassLoader().getResourceAsStream("config.properties")) {
            if (in != null) {
                PROPS.load(in);
            }
        } catch (IOException e) {
            throw new ExceptionInInitializerError("Could not load config.properties: " + e.getMessage());
        }
    }

    private AppConfig() {
    }

    /** Team number T (MediBook-5). */
    public static final int TEAM_NUMBER = getInt("team.number", "MEDIBOOK_TEAM_NUMBER", 5);

    /** Clinic name: MediBook-T. */
    public static final String CLINIC_NAME = "MediBook-" + TEAM_NUMBER;

    public static String getAppointmentServiceUrl() {
        return trimTrailingSlash(get("service.appointment.url", "APPOINTMENT_SERVICE_URL", "http://127.0.0.1:5001"));
    }

    public static String getDoctorServiceUrl() {
        return trimTrailingSlash(get("service.doctor.url", "DOCTOR_SERVICE_URL", "http://127.0.0.1:5002"));
    }

    public static String getBillingServiceUrl() {
        return trimTrailingSlash(get("service.billing.url", "BILLING_SERVICE_URL", "http://127.0.0.1:5003"));
    }

    public static String getPatientServiceUrl() {
        return trimTrailingSlash(get("service.patient.url", "PATIENT_SERVICE_URL", "http://127.0.0.1:5004"));
    }

    public static int getTimeoutSeconds() {
        return getInt("http.timeout.seconds", "HTTP_TIMEOUT_SECONDS", 3);
    }

    public static int getReadTimeoutSeconds() {
        return getInt("http.read.timeout.seconds", "HTTP_READ_TIMEOUT_SECONDS", 12);
    }

    private static String get(String propKey, String envKey, String defaultValue) {
        String envVal = System.getenv(envKey);
        if (envVal != null && !envVal.isBlank()) {
            return envVal.trim();
        }
        String propVal = PROPS.getProperty(propKey);
        if (propVal != null && !propVal.isBlank()) {
            return propVal.trim();
        }
        return defaultValue;
    }

    private static int getInt(String propKey, String envKey, int defaultValue) {
        String raw = get(propKey, envKey, String.valueOf(defaultValue));
        try {
            return Integer.parseInt(raw);
        } catch (NumberFormatException e) {
            return defaultValue;
        }
    }

    private static String trimTrailingSlash(String url) {
        return url.endsWith("/") ? url.substring(0, url.length() - 1) : url;
    }
}
