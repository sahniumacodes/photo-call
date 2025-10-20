import { Stack } from 'expo-router';
import { GestureHandlerRootView } from 'react-native-gesture-handler';

export default function RootLayout() {
  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <Stack
        screenOptions={{
          headerStyle: {
            backgroundColor: '#3b82f6',
          },
          headerTintColor: '#fff',
          headerTitleStyle: {
            fontWeight: 'bold',
          },
        }}
      >
        <Stack.Screen 
          name="index" 
          options={{ 
            title: 'My Contacts',
            headerShown: true
          }} 
        />
        <Stack.Screen 
          name="create" 
          options={{ 
            title: 'Create Contact',
            presentation: 'modal'
          }} 
        />
        <Stack.Screen 
          name="contact/[id]" 
          options={{ 
            title: 'Contact Details'
          }} 
        />
      </Stack>
    </GestureHandlerRootView>
  );
}
