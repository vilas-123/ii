import { Pipe, PipeTransform } from '@angular/core';

@Pipe({ name: 'semicolonLineBreak' })

export class SemicolonLineBreakPipe implements PipeTransform {
  // transform(value: any, args?: any): any {
  //   return value.replace(/;/g, '<br/>');
  // }
  transform(value: string): string {
    return value.replace(/;/g, '<br/>');
  }
}