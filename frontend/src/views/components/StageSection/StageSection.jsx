import { SparkIcon } from "../Icon";
import "./StageSection.css";

/**
 * Seção de uma etapa da investigação (título + conteúdo).
 *
 * Sem `children`, exibe um cartão reservado ("Em breve") — passe `children`
 * quando a etapa estiver implementada.
 *
 * Props: id? (âncora), title, badge?, ai? (ícone de IA), useCase? (informativo),
 * description?, children
 */
function StageSection({
	id,
	title,
	badge,
	ai = false,
	useCase,
	description,
	children,
}) {
	return (
		<section className="stage-section" id={id}>
			<div className="stage-section-heading">
				{ai && <SparkIcon className="stage-section-ai" size={15} />}
				<h2>{title}</h2>
				{badge && <span className="stage-section-badge">{badge}</span>}
			</div>

			{children ?? (
				<div className="stage-section-placeholder">
					<span>{description}</span>
					<span className="stage-section-tag" title={useCase}>
						Em breve
					</span>
				</div>
			)}
		</section>
	);
}

export default StageSection;
