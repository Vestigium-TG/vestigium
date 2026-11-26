// Formatadores compartilhados e auxiliares de exibição para as telas de investigação.

export function formatDate(value) {
	if (!value) {
		return "-";
	}

	return new Intl.DateTimeFormat("pt-BR", {
		dateStyle: "medium",
	}).format(new Date(value));
}

export function formatDateTime(value) {
	if (!value) {
		return "-";
	}

	return new Intl.DateTimeFormat("pt-BR", {
		dateStyle: "short",
		timeStyle: "short",
	}).format(new Date(value));
}

export function formatStatus(status) {
	switch (status) {
		case "in_progress":
		case "em_andamento":
			return "Em andamento";
		case "completed":
		case "concluida":
			return "Concluída";
		case "cancelled":
		case "cancelada":
			return "Cancelada";
		default:
			return status || "-";
	}
}

// Mapeia valores de status legados/do backend para o sufixo da classe CSS.
export function statusClass(status) {
	switch (status) {
		case "em_andamento":
			return "in-progress";
		case "concluida":
			return "completed";
		case "cancelada":
			return "cancelled";
		case "in_progress":
			return "in-progress";
		default:
			return status || "";
	}
}

// Domínio legível de uma URL ("https://www.site.com/a" -> "site.com").
export function getDomain(url) {
	try {
		return new URL(url).hostname.replace(/^www\./, "");
	} catch {
		return url || "";
	}
}
