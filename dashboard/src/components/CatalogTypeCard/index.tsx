import { memo, type CSSProperties, type ReactNode } from "react";
import {
  LingDaWorkCard,
  LingDaWorkCardDesc,
  LingDaWorkCardFooter,
  LingDaWorkCardFooterStart,
  LingDaWorkCardHeader,
  LingDaWorkCardHint,
  LingDaWorkCardIcon,
  LingDaWorkCardName,
  LingDaWorkCardNameRow,
  LingDaWorkCardTitleBlock,
} from "../LingDaWorkCard";

export interface CatalogTypeCardProps {
  accent: string;
  title: string;
  description: string;
  icon: ReactNode;
  hint?: string;
  /** Optional chip shown beside the title (e.g. a category label). */
  tag?: ReactNode;
  configuredBadge?: ReactNode;
  disabled?: boolean;
  /** When true, skip the tinted icon chip (for full-bleed brand logos). */
  plainIcon?: boolean;
  onClick: () => void;
}

export const CatalogTypeCard = memo(function CatalogTypeCard({
  accent,
  title,
  description,
  icon,
  hint,
  tag,
  configuredBadge,
  disabled = false,
  plainIcon = false,
  onClick,
}: CatalogTypeCardProps) {
  return (
    <LingDaWorkCard
      clickable={!disabled}
      style={
        {
          opacity: disabled ? 0.62 : 1,
          cursor: disabled ? "not-allowed" : undefined,
          position: "relative",
          "--catalog-accent": accent,
        } as CSSProperties
      }
      onClick={() => !disabled && onClick()}
      role="button"
      tabIndex={disabled ? -1 : 0}
      onKeyDown={(e) => e.key === "Enter" && !disabled && onClick()}
    >
      {configuredBadge}
      <LingDaWorkCardHeader centered>
        <LingDaWorkCardIcon
          style={
            plainIcon ? undefined : { color: accent, background: "transparent" }
          }
        >
          {icon}
        </LingDaWorkCardIcon>
        <LingDaWorkCardTitleBlock>
          <LingDaWorkCardNameRow>
            <LingDaWorkCardName title={title}>{title}</LingDaWorkCardName>
            {tag}
          </LingDaWorkCardNameRow>
        </LingDaWorkCardTitleBlock>
      </LingDaWorkCardHeader>
      <LingDaWorkCardDesc title={description}>
        {description || "\u00a0"}
      </LingDaWorkCardDesc>
      <LingDaWorkCardFooter>
        <LingDaWorkCardFooterStart>
          {hint ? <LingDaWorkCardHint>{hint}</LingDaWorkCardHint> : null}
        </LingDaWorkCardFooterStart>
      </LingDaWorkCardFooter>
    </LingDaWorkCard>
  );
});
