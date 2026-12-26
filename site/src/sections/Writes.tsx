import { Manifest } from '../components/Manifest';
import { Section, Tag } from '../components/ui';
import { STACK_PRESETS, type StackPresetId } from '../data/site';

export function Writes({ stackId }: { stackId: StackPresetId }) {
  const preset = STACK_PRESETS.find((p) => p.id === stackId) ?? STACK_PRESETS[0];
  const names = preset ? [...preset.skills] : ['go-architect', 'docker-architect', 'cli-tool-architect'];
  const pinned = preset?.pinned ?? 'go-architect';
  const dirLabel = preset?.dirLabel ?? '~/demo — a Go project';
  const isReal = Boolean(preset?.real);
  const countWord = names.length === 3 ? 'three' : String(names.length);

  return (
    <Section id="writes" labelledBy="d-wr-h" tone="sunken">
      <div className="container writes">
        <div className="reveal">
          <div className="rule" aria-hidden="true" />
          <p className="call-marker">
            <span className="call__number">3</span> after call 3
          </p>
          <h2 id="d-wr-h">It lands in two files you commit.</h2>
          <p className="lede">
            <code>install_skills</code> writes the skills into <code>.rsk/rsk.mod</code> and their exact versions into{' '}
            <code>.rsk/rsk.lock</code>. Whoever clones the repo runs <code>rsk install</code> and gets the same{' '}
            {countWord}, at the same versions. Think <code>go.mod</code> and <code>go.sum</code>, for your agent’s
            skills.
          </p>
        </div>
        <Manifest
          names={names}
          pinned={pinned}
          dirLabel={dirLabel}
          stackKey={preset?.id ?? 'go'}
          second="install_skills · approved by you"
          agent
          caption={
            isReal ? (
              <>
                <Tag tone="sample">sample project</Tag> Same scratch folder as above. The <code>rsk new</code> lines are
                a real run (paths shortened); the ◆ line stands for call 3. The file contents are what{' '}
                <code>internal/install/apply.go</code> writes for those three skills, with versions from the registry on
                2026-11-04 — not a capture.
              </>
            ) : (
              <>
                <Tag tone="sample">sample stack</Tag> Synced with your <strong>{preset?.label}</strong> choice in the
                hero playground. Versions come straight from <code>catalog.json</code>; the file layout matches{' '}
                <code>internal/install/apply.go</code>.
              </>
            )
          }
        />
      </div>
    </Section>
  );
}
