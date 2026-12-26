import { useCallback, useEffect, useRef, useState } from 'react';

import { CLIENT_HUBS, type ClientHubId, CODING_CLIENTS } from '../data/site';
import { BezierWireOverlay, measureWire, Tag, type WireSegment } from './ui';

/**
 * Interactive 1 -> 3 -> 10 symlink fan-out schematic showing how one cache copy
 * serves Claude Code, OpenCode, and all eight shared Agent Skills clients.
 */
export function ClientFanOut() {
  const stageRef = useRef<HTMLDivElement>(null);
  const cacheRef = useRef<HTMLDivElement>(null);
  const hubRefs = useRef<Partial<Record<ClientHubId, HTMLButtonElement | null>>>({});
  const clientRefs = useRef<Record<string, HTMLButtonElement | null>>({});

  const [selectedClient, setSelectedClient] = useState<string>('claude-code');
  const [hoveredClient, setHoveredClient] = useState<string | null>(null);
  const [wires, setWires] = useState<WireSegment[]>([]);

  const activeClientId = hoveredClient ?? selectedClient;
  const activeClient = CODING_CLIENTS.find((c) => c.id === activeClientId) ?? CODING_CLIENTS[0];
  const activeHub = CLIENT_HUBS.find((h) => h.id === activeClient?.hub) ?? CLIENT_HUBS[0];

  const recomputeWires = useCallback(() => {
    const container = stageRef.current;
    const cacheEl = cacheRef.current;
    if (!container || !cacheEl || !activeClient) {
      setWires([]);
      return;
    }

    const idle: WireSegment[] = [];
    const active: WireSegment[] = [];

    for (const hub of CLIENT_HUBS) {
      const hubEl = hubRefs.current[hub.id] ?? null;
      const isActiveHub = hub.id === activeClient.hub;
      const seg = measureWire(container, cacheEl, hubEl, `cache-${hub.id}`, {
        tone: isActiveHub && activeClient.writesEnabled ? 'human' : 'accent',
        active: isActiveHub,
        pulse: isActiveHub,
      });
      if (seg) (isActiveHub ? active : idle).push(seg);
    }

    for (const client of CODING_CLIENTS) {
      const hubEl = hubRefs.current[client.hub] ?? null;
      const clientEl = clientRefs.current[client.id] ?? null;
      const isActiveClient = client.id === activeClient.id;
      const seg = measureWire(container, hubEl, clientEl, `hub-${client.id}`, {
        tone: isActiveClient && client.writesEnabled ? 'human' : 'accent',
        active: isActiveClient,
        pulse: isActiveClient,
      });
      if (seg) (isActiveClient ? active : idle).push(seg);
    }

    setWires([...idle, ...active]);
  }, [activeClient]);

  useEffect(() => {
    recomputeWires();
    const container = stageRef.current;
    if (!container) return;
    const ro = new ResizeObserver(recomputeWires);
    ro.observe(container);
    window.addEventListener('resize', recomputeWires, { passive: true });
    return () => {
      ro.disconnect();
      window.removeEventListener('resize', recomputeWires);
    };
  }, [recomputeWires]);

  return (
    <section className="client-fanout reveal" aria-labelledby="client-fanout-h">
      <div className="client-fanout__head">
        <div>
          <p className="step-label" style={{ marginTop: 0 }}>
            Symlink fan-out <Tag tone="readonly">internal/tool</Tag>
          </p>
          <h3 id="client-fanout-h" className="client-fanout__title">
            One cache copy, three folders, ten coding clients.
          </h3>
        </div>
        <p className="client-fanout__hint">
          Hover or select any client to trace its symlink path, MCP config file, and permission tier.
        </p>
      </div>

      <div ref={stageRef} className="client-fanout__stage">
        <BezierWireOverlay containerRef={stageRef} segments={wires} className="client-fanout__wires" />

        <div className="client-fanout__col client-fanout__col--cache">
          <div ref={cacheRef} className="client-fanout__cache">
            <span className="client-fanout__eyebrow">Single source</span>
            <code className="client-fanout__path">~/.config/rsk/cache/&lt;skill&gt;</code>
            <span className="client-fanout__sub">1 copy on disk · symlinked per project</span>
          </div>
        </div>

        <div className="client-fanout__col client-fanout__col--hubs">
          {CLIENT_HUBS.map((hub) => {
            const isActive = activeClient?.hub === hub.id;
            const firstClient = CODING_CLIENTS.find((c) => c.hub === hub.id);
            return (
              <button
                key={hub.id}
                ref={(el) => {
                  hubRefs.current[hub.id] = el;
                }}
                type="button"
                className={`client-fanout__hub${isActive ? ' is-active' : ''}${isActive && activeClient?.writesEnabled ? ' is-human' : ''}`}
                onClick={() => firstClient && setSelectedClient(firstClient.id)}
              >
                <span className="client-fanout__eyebrow">{hub.label}</span>
                <code className="client-fanout__path">{hub.folder}</code>
                <span className="client-fanout__badge">{hub.countLabel}</span>
              </button>
            );
          })}
        </div>

        <ul className="client-fanout__col client-fanout__col--clients" aria-label="Supported coding clients">
          {CODING_CLIENTS.map((client) => {
            const isSelected = selectedClient === client.id;
            const isActive = activeClient?.id === client.id;
            return (
              <li key={client.id}>
                <button
                  ref={(el) => {
                    clientRefs.current[client.id] = el;
                  }}
                  type="button"
                  className={`client-fanout__node${isActive ? ' is-active' : ''}${client.writesEnabled ? ' is-write' : ''}`}
                  aria-pressed={isSelected}
                  onPointerEnter={() => setHoveredClient(client.id)}
                  onPointerLeave={() => setHoveredClient(null)}
                  onFocus={() => setHoveredClient(client.id)}
                  onBlur={() => setHoveredClient(null)}
                  onClick={() => setSelectedClient(client.id)}
                >
                  <span className="client-fanout__node-dot" aria-hidden="true" />
                  <span className="client-fanout__node-name">{client.name}</span>
                  <span className="client-fanout__node-meta">{client.writesEnabled ? '9 tools' : '6 tools'}</span>
                </button>
              </li>
            );
          })}
        </ul>
      </div>

      {activeClient && activeHub ? (
        <div className={`client-fanout__detail${activeClient.writesEnabled ? ' is-write' : ''}`} aria-live="polite">
          <div className="client-fanout__detail-head">
            <div className="client-fanout__detail-title">
              <strong>{activeClient.name}</strong>
              <code>{activeClient.id}</code>
            </div>
            <Tag tone={activeClient.writesEnabled ? 'destructive' : 'readonly'}>{activeClient.toolsTier}</Tag>
          </div>
          <dl className="client-fanout__specs">
            <div>
              <dt>Project skills</dt>
              <dd>
                <code>{activeHub.folder}&lt;skill&gt;</code>
              </dd>
            </div>
            <div>
              <dt>MCP config</dt>
              <dd>
                <code>{activeClient.mcpFile}</code>
              </dd>
            </div>
            <div>
              <dt>Global skills</dt>
              <dd>
                <code>{activeClient.globalDir}</code>
              </dd>
            </div>
            <div>
              <dt>Command</dt>
              <dd>
                <code>{activeClient.mcpCmd}</code>
              </dd>
            </div>
          </dl>
          <p className="client-fanout__detail-note">{activeClient.note}</p>
        </div>
      ) : null}
    </section>
  );
}
