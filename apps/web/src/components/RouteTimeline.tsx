import { Link } from "react-router-dom";
import { buildRoutePointLink, type RoutePointLinkTarget } from "../lib/routeNavigation";
import type { RoutePointView } from "../types";

export function RouteTimeline({
  origin,
  target,
  title,
  points,
  pointHref,
}: {
  origin: string;
  target: string;
  title: string;
  points: RoutePointView[];
  pointHref?: (point: RoutePointView) => RoutePointLinkTarget;
}) {
  return (
    <div className="route-linear-panel">
      <div className="route-linear-endpoints" aria-hidden="true">
        <span>شروع مسیر · {origin}</span>
        <span>پایان مسیر · {target}</span>
      </div>
      <div className="route-linear-track" aria-label={`بخش‌های مسیر ${title}`}>
        {points.map((point, index) => {
          const linkTarget = pointHref ? pointHref(point) : buildRoutePointLink(point.href, undefined);
          return (
            <Link
              key={point.slug}
              className={`route-linear-point ${point.state}`}
              to={linkTarget.pathname}
              state={linkTarget.state}
              aria-label={`مشاهدهٔ جزئیات ${point.name}`}
            >
              <span className="route-linear-node">
                <span className="marker-weather">{point.icon}</span>
              </span>
              <span className="route-linear-point-name">{point.name}</span>
              <span className="route-linear-order"><bdi>{index + 1}</bdi></span>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
