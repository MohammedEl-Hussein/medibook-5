<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Register - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/styles.css">
</head>
<body>
<header class="navbar">
    <div class="container navbar-inner">
        <a class="brand" href="${pageContext.request.contextPath}/login.jsp">
            <span class="brand-mark">+</span>
            <span class="brand-text">
                <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" />
                <span class="brand-sub">Clinic Appointment System</span>
            </span>
        </a>
        <div class="nav-actions">
            <a class="btn btn-secondary btn-sm" href="${pageContext.request.contextPath}/login.jsp">Login</a>
        </div>
    </div>
</header>

<main class="main-content">
    <div class="container">
        <div class="auth-wrapper">
            <div class="auth-header">
                <div class="auth-icon">+</div>
                <h1>Create Patient Account</h1>
                <p>Register with <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /> in seconds.</p>
            </div>

            <c:if test="${not empty errorMessage}">
                <div class="alert alert-danger">
                    <c:out value="${errorMessage}" />
                </div>
            </c:if>

            <div class="card card-elevated auth-card">
                <form method="post" action="${pageContext.request.contextPath}/register">
                    <div class="form-group">
                        <label class="form-label" for="name">Full Name</label>
                        <input class="form-control" type="text" id="name" name="name"
                               value="${fn:escapeXml(formName)}" placeholder="e.g. Sara Ahmed" required>
                    </div>

                    <div class="form-group">
                        <label class="form-label" for="email">Email</label>
                        <input class="form-control" type="email" id="email" name="email"
                               value="${fn:escapeXml(formEmail)}" placeholder="sara@example.com" required>
                    </div>

                    <div class="form-group">
                        <label class="form-label" for="phone">Phone</label>
                        <input class="form-control" type="tel" id="phone" name="phone"
                               value="${fn:escapeXml(formPhone)}" placeholder="01012345678"
                               pattern="01[0-9]{9}" maxlength="11"
                               title="Phone must be 11 digits starting with 01" required>
                        <p class="form-hint">11 digits starting with 01.</p>
                    </div>

                    <div class="form-group">
                        <label class="form-label" for="password">Password</label>
                        <input class="form-control" type="password" id="password" name="password"
                               minlength="6" placeholder="At least 6 characters" required>
                    </div>

                    <div class="form-group">
                        <label class="form-label" for="insurance_plan_code">Insurance Plan</label>
                        <select class="form-control" id="insurance_plan_code" name="insurance_plan_code">
                            <option value="" ${empty formInsurance ? 'selected' : ''}>None</option>
                            <option value="BASIC" ${formInsurance eq 'BASIC' ? 'selected' : ''}>BASIC</option>
                            <option value="GOLD" ${formInsurance eq 'GOLD' ? 'selected' : ''}>GOLD</option>
                            <option value="STAFF" ${formInsurance eq 'STAFF' ? 'selected' : ''}>STAFF</option>
                        </select>
                    </div>

                    <button type="submit" class="btn btn-primary btn-lg btn-block">Create Account</button>
                </form>
            </div>

            <p class="auth-footer">
                Already registered?
                <a href="${pageContext.request.contextPath}/login.jsp">Login</a>
            </p>
        </div>
    </div>
</main>

<footer class="footer">
    <div class="container footer-inner">
        <span><c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></span>
        <span>IS434 Service-Oriented Architecture</span>
    </div>
</footer>
</body>
</html>
