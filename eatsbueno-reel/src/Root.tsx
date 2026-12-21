import {Composition} from 'remotion';
import {Hook, HOOK_FRAMES} from './Hook';

export const Root: React.FC = () => (
  <Composition id="HookTest" component={Hook} durationInFrames={HOOK_FRAMES} fps={25} width={1080} height={1920} />
);
