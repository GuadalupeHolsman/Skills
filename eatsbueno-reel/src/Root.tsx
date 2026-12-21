import {Composition} from 'remotion';
import {Reel, REEL_FRAMES} from './Reel';

export const Root: React.FC = () => (
  <>
    <Composition id="Reel" component={Reel} durationInFrames={REEL_FRAMES} fps={25} width={1080} height={1920} defaultProps={{sfx: true}} />
    <Composition id="ReelClean" component={Reel} durationInFrames={REEL_FRAMES} fps={25} width={1080} height={1920} defaultProps={{sfx: false}} />
  </>
);
