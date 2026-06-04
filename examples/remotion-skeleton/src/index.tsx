import { Composition, registerRoot } from 'remotion';
import { TitleAndDiagram } from './TitleAndDiagram';

const Root: React.FC = () => (
  <Composition
    id="TitleAndDiagram"
    component={TitleAndDiagram}
    durationInFrames={360}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{
      title: 'Azure Video Factory',
      diagramSrc: '/diagram.png',
      audioSrc: '/narration.wav',
    }}
  />
);

registerRoot(Root);
