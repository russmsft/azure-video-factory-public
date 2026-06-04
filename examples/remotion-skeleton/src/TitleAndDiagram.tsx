import { AbsoluteFill, Audio, Img, staticFile } from 'remotion';

type Props = {
  title: string;
  diagramSrc: string;
  audioSrc: string;
};

export const TitleAndDiagram: React.FC<Props> = ({ title, diagramSrc, audioSrc }) => (
  <AbsoluteFill style={{ background: '#0b1220', color: 'white', fontFamily: 'Inter, sans-serif' }}>
    <h1 style={{ fontSize: 96, margin: 60 }}>{title}</h1>
    <Img
      src={staticFile(diagramSrc)}
      style={{ width: '80%', alignSelf: 'center', marginTop: 40 }}
    />
    <Audio src={staticFile(audioSrc)} />
  </AbsoluteFill>
);
