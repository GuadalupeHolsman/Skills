import React from "react";
import { Composition } from "remotion";
import { Stick } from "./Stick";
import { TOTAL } from "./words";

export const Root: React.FC = () => (
  <Composition id="Stick" component={Stick} durationInFrames={TOTAL} fps={30} width={1080} height={1920} />
);
