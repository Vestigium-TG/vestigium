import { useCallback, useEffect, useState } from "react";
import sourceModel from "../models/sourceModel";

// Fontes registradas na investigação (compartilhadas por todas as suas afirmações).
export default function useSourcesController(investigationId) {
	const [sources, setSources] = useState([]);
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState("");

	useEffect(() => {
		let cancelled = false;

		async function load() {
			try {
				setLoading(true);
				setError("");
				const list = await sourceModel.list(investigationId);
				if (!cancelled) {
					setSources(list ?? []);
				}
			} catch (requestError) {
				console.error("Erro ao carregar fontes:", requestError);
				if (!cancelled) {
					setError(
						requestError.response?.data?.detail ||
							"Não foi possível carregar as fontes.",
					);
				}
			} finally {
				if (!cancelled) {
					setLoading(false);
				}
			}
		}

		load();

		return () => {
			cancelled = true;
		};
	}, [investigationId]);

	// RN07: apenas a fonte escolhida pelo investigador entra na investigação.
	// Repassa os erros da API para que o chamador possa exibir a mensagem.
	const register = useCallback(
		async (source) => {
			const existing = sources.find((item) => item.url === source.url);
			if (existing) return existing;

			const created = await sourceModel.register(
				investigationId,
				source,
			);
			setSources((current) => [...current, created]);
			return created;
		},
		[sources, investigationId],
	);

	return { sources, loading, error, register };
}
