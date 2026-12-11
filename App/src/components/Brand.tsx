import { useId } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import Svg, { Defs, LinearGradient, Stop, Text as SvgText } from 'react-native-svg';
import { blueGradientBg, palette } from '../theme/tokens';

export function Brand({ subtitle }: { subtitle?: string }) {
  const uid = useId().replace(/[^a-zA-Z0-9]/g, '');
  const textGradId = `bt${uid}`;
  return (
    <View style={s.row}>
      <View style={s.logo}>
        <Icon name="wind" color="#FFFFFF" size={20} />
      </View>
      <View>
        <Svg width={104} height={26} viewBox="0 0 104 26">
          <Defs>
            <LinearGradient id={textGradId} x1="0%" y1="0%" x2="100%" y2="0%">
              <Stop offset="0%" stopColor="#093BB0" />
              <Stop offset="55%" stopColor="#136AE8" />
              <Stop offset="100%" stopColor="#1C9BF6" />
            </LinearGradient>
          </Defs>
          <SvgText
            x="0"
            y="20"
            fill={`url(#${textGradId})`}
            fontSize="21"
            fontWeight="800"
            letterSpacing="-0.6"
          >
            AirRoom
          </SvgText>
        </Svg>
        {!!subtitle && <Text style={s.sub}>{subtitle}</Text>}
      </View>
    </View>
  );
}

const s = StyleSheet.create({
  row: { flexDirection: 'row', gap: 10, alignItems: 'center' },
  logo: {
    borderRadius: 13,
    width: 38,
    height: 38,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  sub: { fontSize: 11.5, color: palette.sub, marginTop: -2, fontWeight: '500' },
});
